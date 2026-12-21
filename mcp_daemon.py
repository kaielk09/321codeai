"""Persistent localhost bridge for optional Roblox Studio MCP servers."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import main as core
from mcp_integration import MCPError, MCPManager

HOST = "127.0.0.1"
PORT = 32182
TOKEN_FILE = core.APP_DIR / "mcp_daemon.token"
MAX_REQUEST = 1_000_000


def load_token() -> str:
    try:
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


async def serve() -> None:
    manager = MCPManager()
    token = load_token()
    if not token:
        raise RuntimeError("Missing local MCP bridge token.")

    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            raw = await asyncio.wait_for(reader.readline(), timeout=10)
            if len(raw) > MAX_REQUEST:
                raise ValueError("MCP request too large.")
            request = json.loads(raw.decode("utf-8"))
            if request.get("token") != token:
                raise PermissionError("Invalid local bridge token.")
            action = str(request.get("action", ""))
            if action == "connect":
                tools = await manager.connect_stdio(
                    str(request.get("name", "")),
                    str(request.get("command", "")),
                    list(request.get("args", [])),
                    timeout=30,
                )
                result = {"connected": True, "tools": tools, "servers": manager.status()}
            elif action == "status":
                result = {"servers": manager.status(), "tools": manager.get_tool_definitions()}
            elif action == "call":
                result = await manager.call_tool(
                    str(request.get("server", "")),
                    str(request.get("tool", "")),
                    request.get("arguments", {}) if isinstance(request.get("arguments", {}), dict) else {},
                )
            elif action == "disconnect":
                await manager.disconnect(str(request.get("name", "")))
                result = {"servers": manager.status()}
            elif action == "shutdown":
                await manager.close()
                result = {"stopped": True}
            else:
                raise ValueError("Unknown MCP bridge action.")
            payload = {"ok": True, "result": result}
        except Exception as exc:
            payload = {"ok": False, "error": str(exc)}
        try:
            writer.write((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
            await writer.drain()
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

    server = await asyncio.start_server(handle, HOST, PORT, limit=MAX_REQUEST + 1)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        pass
