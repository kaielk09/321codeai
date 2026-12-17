"""Persistent, validated MCP client support for 321 Code.

The manager keeps one MCP session alive between tool discovery and invocation.
It intentionally never logs environment values or HTTP authorization headers.
"""
from __future__ import annotations

import json
from contextlib import AsyncExitStack
from urllib.parse import urlparse


def _validate_http_url(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Brak adresu serwera MCP.")
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" and not (
        parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    ):
        raise ValueError("MCP HTTP wymaga HTTPS albo lokalnego adresu (localhost).")
    if not parsed.hostname:
        raise ValueError("Nieprawidłowy adres serwera MCP.")
    return url.strip()


def parse_roblox_mcp_config(raw: str) -> dict:
    """Parse common MCP JSON formats and return one normalized Roblox server."""
    try:
        config = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Nieprawidłowy JSON (linia {exc.lineno}, kolumna {exc.colno}).") from exc
    if not isinstance(config, dict):
        raise ValueError("Główny element JSON musi być obiektem.")
    entries = config.get("mcpServers", config.get("servers", config))
    if not isinstance(entries, dict) or not entries:
        raise ValueError("Nie znaleziono obiektu mcpServers z konfiguracją serwera.")
    candidates = [
        (name, value) for name, value in entries.items()
        if isinstance(name, str) and isinstance(value, dict) and "roblox" in name.lower()
    ]
    if not candidates and len(entries) == 1:
        candidates = [(name, value) for name, value in entries.items() if isinstance(value, dict)]
    if len(candidates) != 1:
        raise ValueError("JSON musi wskazywać dokładnie jeden serwer Roblox MCP.")
    _, item = candidates[0]
    server = {"name": "Roblox Studio", "enabled": True}
    if isinstance(item.get("command"), str) and item["command"].strip():
        args = item.get("args", [])
        env = item.get("env", {})
        if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
            raise ValueError("Pole args musi być tablicą tekstów.")
        if not isinstance(env, dict) or not all(
            isinstance(key, str) and isinstance(value, str) for key, value in env.items()
        ):
            raise ValueError("Pole env musi być obiektem tekstowych zmiennych.")
        server.update({
            "transport": "stdio", "command": item["command"].strip(),
            "args": args, "env": env,
        })
    elif isinstance(item.get("url"), str):
        headers = item.get("headers", {})
        if not isinstance(headers, dict) or not all(
            isinstance(key, str) and isinstance(value, str) for key, value in headers.items()
        ):
            raise ValueError("Pole headers musi być obiektem tekstowych nagłówków.")
        server.update({
            "transport": "http", "url": _validate_http_url(item["url"]),
            "headers": headers,
        })
    else:
        raise ValueError("Serwer MCP musi zawierać pole 'command' albo 'url'.")
    return server


def safe_server_summary(server: dict) -> str:
    """Return a confirmation summary with secret values redacted."""
    safe = dict(server)
    if isinstance(safe.get("env"), dict):
        safe["env"] = {key: ("••••••" if value else "") for key, value in safe["env"].items()}
    if isinstance(safe.get("headers"), dict):
        safe["headers"] = {
            key: ("••••••" if value else "") for key, value in safe["headers"].items()
        }
    return json.dumps(safe, ensure_ascii=False, indent=2)


class MCPConnection:
    """Owns a live MCP transport/session until disconnect or application exit."""

    def __init__(self):
        self._stack: AsyncExitStack | None = None
        self.session = None
        self.server_name: str | None = None
        self.transport: str | None = None

    @property
    def connected(self) -> bool:
        return self.session is not None

    async def connect(self, server: dict):
        await self.disconnect()
        stack = AsyncExitStack()
        try:
            from mcp import ClientSession, StdioServerParameters
            transport = server.get("transport", "stdio")
            if transport == "stdio":
                command = server.get("command")
                args = server.get("args", [])
                env = server.get("env")
                if not isinstance(command, str) or not command.strip():
                    raise ValueError("Brak poprawnej komendy serwera MCP.")
                if not isinstance(args, list) or not all(isinstance(x, str) for x in args):
                    raise ValueError("Nieprawidłowe argumenty serwera MCP.")
                if env is not None and (
                    not isinstance(env, dict)
                    or not all(isinstance(k, str) and isinstance(v, str) for k, v in env.items())
                ):
                    raise ValueError("Nieprawidłowe zmienne środowiskowe serwera MCP.")
                read, write = await stack.enter_async_context(
                    __import__("mcp.client.stdio", fromlist=["stdio_client"]).stdio_client(
                        StdioServerParameters(command=command, args=args, env=env)
                    )
                )
            elif transport == "http":
                from mcp.client.streamable_http import streamablehttp_client
                url = _validate_http_url(server.get("url", ""))
                headers = server.get("headers", {})
                if not isinstance(headers, dict) or not all(
                    isinstance(k, str) and isinstance(v, str) for k, v in headers.items()
                ):
                    raise ValueError("Nieprawidłowe nagłówki HTTP serwera MCP.")
                read, write, _ = await stack.enter_async_context(
                    streamablehttp_client(url, headers=headers)
                )
            else:
                raise ValueError("Nieobsługiwany transport MCP.")
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            self._stack = stack
            self.session = session
            self.server_name = server.get("name", "MCP")
            self.transport = transport
            return await self.list_tools()
        except BaseException:
            await stack.aclose()
            raise

    async def list_tools(self) -> list[dict]:
        if not self.session:
            raise RuntimeError("Brak aktywnego połączenia MCP.")
        result = await self.session.list_tools()
        return [
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema,
            }
            for tool in result.tools
        ]

    async def call_tool(self, name: str, arguments: dict) -> str:
        if not self.session:
            raise RuntimeError("Brak aktywnego połączenia MCP.")
        if not isinstance(arguments, dict):
            raise ValueError("Argumenty narzędzia muszą być obiektem JSON.")
        tools = await self.list_tools()
        tool = next((item for item in tools if item["name"] == name), None)
        if tool is None:
            raise ValueError("Serwer nie udostępnia wskazanego narzędzia.")
        result = await self.session.call_tool(name, arguments=arguments)
        parts = [
            block.text for block in getattr(result, "content", [])
            if getattr(block, "text", None)
        ]
        structured = getattr(result, "structured_content", None)
        if structured is not None:
            parts.append(json.dumps(structured, ensure_ascii=False))
        if getattr(result, "is_error", False):
            raise RuntimeError("MCP tool error: " + "\\n".join(parts))
        return "\\n".join(parts)[:20000] or "Narzędzie zakończyło działanie bez tekstowego wyniku."

    async def disconnect(self):
        stack, self._stack = self._stack, None
        self.session = None
        self.server_name = None
        self.transport = None
        if stack is not None:
            await stack.aclose()
