"""Optional Roblox Studio Model Context Protocol client for 321 Code.

MCP is an add-on: importing 321 Code does not require the MCP package.
Server processes are started only after an explicit connect request.
"""
from __future__ import annotations

import asyncio
import contextlib
import os
import shutil
import subprocess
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
    """Manage the optional local Roblox Studio MCP stdio connection."""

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
            raise MCPError("Brakuje opcjonalnego dodatku MCP. Zainstaluj opcjonalny pakiet poleceniem: python -m pip install 'mcp>=1.2,<2'.") from exc

        await self.disconnect(name)
        stack = AsyncExitStack()
        try:
            launch_command = executable or command
            launch_args = list(args or [])
            if os.name == "nt" and str(launch_command).lower().endswith((".cmd", ".bat")):
                # Windows command shims (npm/npx) must be launched through cmd.exe.
                command_line = subprocess.list2cmdline([launch_command, *launch_args])
                launch_command = os.environ.get("COMSPEC", "cmd.exe")
                launch_args = ["/d", "/s", "/c", command_line]
            parameters = StdioServerParameters(
                command=launch_command,
                args=launch_args,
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
