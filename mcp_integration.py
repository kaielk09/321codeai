"""Optional Model Context Protocol (MCP) client for 321 Code.

MCP is an add-on: importing 321 Code does not require the MCP package.
Server processes are started only after an explicit connect request.
"""
from __future__ import annotations

import asyncio
import contextlib
import os
import shutil
from contextlib import AsyncExitStack
from dataclasses import dataclass
from typing import Any


@dataclass
class MCPConnection:
    name: str
    transport: str
    session: Any
    stack: AsyncExitStack
    tools: list[dict]


class MCPError(RuntimeError):
    """Raised when an MCP server cannot be connected to or used."""


class MCPManager:
    """Manage optional stdio and Streamable HTTP MCP server connections."""

    def __init__(self) -> None:
        self.connections: dict[str, MCPConnection] = {}
        self._lock = asyncio.Lock()

    @staticmethod
    def _tool_schema(tool: Any, server_name: str) -> dict:
        return {
            "type": "function",
            "function": {
                "name": f"mcp__{server_name}__{tool.name}",
                "description": (getattr(tool, "description", None) or
                                f"MCP tool {tool.name} from {server_name}")[:4000],
                "parameters": getattr(tool, "inputSchema", None) or {
                    "type": "object", "properties": {}
                },
            },
        }

    async def connect_stdio(
        self, name: str, command: str, args: list[str] | None = None,
        env: dict[str, str] | None = None, timeout: float = 20,
    ) -> list[dict]:
        name = name.strip()
        command = command.strip()
        if not name or not command:
            raise MCPError("Podaj nazwę serwera i komendę uruchamiającą.")
        executable = shutil.which(command)
        if not executable and not os.path.isfile(command):
            raise MCPError(f"Nie znaleziono programu MCP: {command}")
        try:
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client
        except ImportError as exc:
            raise MCPError("Brakuje dodatku MCP. Zainstaluj zależności: pip install 'mcp>=1.2,<2'.") from exc

        await self.disconnect(name)
        stack = AsyncExitStack()
        try:
            parameters = StdioServerParameters(
                command=executable or command,
                args=args or [],
                env={**os.environ, **(env or {})},
            )
            read_stream, write_stream = await asyncio.wait_for(
                stack.enter_async_context(stdio_client(parameters)), timeout=timeout
            )
            session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
            await asyncio.wait_for(session.initialize(), timeout=timeout)
            result = await asyncio.wait_for(session.list_tools(), timeout=timeout)
            tools = list(result.tools)
            self.connections[name] = MCPConnection(name, "stdio", session, stack, tools)
            return [self._tool_schema(tool, name) for tool in tools]
        except Exception as exc:
            await stack.aclose()
            raise MCPError(f"Nie udało się połączyć z serwerem MCP '{name}': {exc}") from exc

    async def connect_http(
        self, name: str, url: str, headers: dict[str, str] | None = None,
        timeout: float = 20,
    ) -> list[dict]:
        name = name.strip()
        url = url.strip()
        if not name or not url.startswith(("http://", "https://")):
            raise MCPError("Podaj nazwę serwera i prawidłowy adres HTTP/HTTPS.")
        try:
            from mcp import ClientSession
            from mcp.client.streamable_http import streamablehttp_client
        except ImportError as exc:
            raise MCPError("Brakuje dodatku MCP. Zainstaluj zależności: pip install 'mcp>=1.2,<2'.") from exc

        await self.disconnect(name)
        stack = AsyncExitStack()
        try:
            read_stream, write_stream, _ = await asyncio.wait_for(
                stack.enter_async_context(streamablehttp_client(url, headers=headers or {})),
                timeout=timeout,
            )
            session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
            await asyncio.wait_for(session.initialize(), timeout=timeout)
            result = await asyncio.wait_for(session.list_tools(), timeout=timeout)
            tools = list(result.tools)
            self.connections[name] = MCPConnection(name, "http", session, stack, tools)
            return [self._tool_schema(tool, name) for tool in tools]
        except Exception as exc:
            await stack.aclose()
            raise MCPError(f"Nie udało się połączyć z serwerem MCP '{name}': {exc}") from exc

    async def connect_config(self, config: dict, timeout: float = 20) -> dict[str, list[dict]]:
        """Connect servers from a standard mcpServers JSON configuration."""
        if not isinstance(config, dict):
            raise MCPError("Główny element konfiguracji MCP musi być obiektem JSON.")
        servers = config.get("mcpServers", config.get("servers"))
        if not isinstance(servers, dict) or not servers:
            raise MCPError("JSON musi zawierać niepusty obiekt 'mcpServers'.")
        connected: dict[str, list[dict]] = {}
        for name, spec in servers.items():
            if not isinstance(name, str) or not name.strip() or not isinstance(spec, dict):
                raise MCPError("Każdy serwer musi mieć nazwę i konfigurację będącą obiektem JSON.")
            if isinstance(spec.get("url"), str):
                connected[name] = await self.connect_http(
                    name, spec["url"], headers=spec.get("headers") or {}, timeout=timeout
                )
            elif isinstance(spec.get("command"), str):
                args = spec.get("args") or []
                env = spec.get("env") or {}
                if not isinstance(args, list) or not all(isinstance(item, str) for item in args):
                    raise MCPError(f"Serwer '{name}': 'args' musi być tablicą tekstów.")
                if not isinstance(env, dict) or not all(
                    isinstance(key, str) and isinstance(value, str) for key, value in env.items()
                ):
                    raise MCPError(f"Serwer '{name}': 'env' musi być obiektem tekstów.")
                connected[name] = await self.connect_stdio(
                    name, spec["command"], args=args, env=env, timeout=timeout
                )
            else:
                raise MCPError(f"Serwer '{name}' musi mieć pole 'command' albo 'url'.")
        return connected

    def get_tool_definitions(self) -> list[dict]:
        definitions = []
        for name, connection in self.connections.items():
            definitions.extend(self._tool_schema(tool, name) for tool in connection.tools)
        return definitions

    async def call_tool(self, server_name: str, tool_name: str, arguments: dict) -> Any:
        connection = self.connections.get(server_name)
        if not connection:
            raise MCPError(f"Serwer MCP '{server_name}' nie jest połączony.")
        available = {tool.name for tool in connection.tools}
        if tool_name not in available:
            raise MCPError(f"Serwer '{server_name}' nie udostępnia narzędzia '{tool_name}'.")
        try:
            result = await connection.session.call_tool(tool_name, arguments)
            return {
                "isError": bool(getattr(result, "isError", False)),
                "content": [
                    {"type": getattr(item, "type", "text"),
                     "text": getattr(item, "text", str(item))}
                    for item in (getattr(result, "content", None) or [])
                ],
                "structuredContent": getattr(result, "structuredContent", None),
            }
        except Exception as exc:
            raise MCPError(f"Wywołanie narzędzia {server_name}/{tool_name} nie powiodło się: {exc}") from exc

    async def disconnect(self, name: str) -> None:
        connection = self.connections.pop(name, None)
        if connection:
            with contextlib.suppress(Exception):
                await connection.stack.aclose()

    async def close(self) -> None:
        names = list(self.connections)
        for name in names:
            await self.disconnect(name)

    def status(self) -> list[dict]:
        return [
            {"name": name, "transport": item.transport,
             "tools": [tool.name for tool in item.tools]}
            for name, item in self.connections.items()
        ]
