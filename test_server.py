"""Smoke test: start the gmail-calendar server over stdio, list its tools,
and call list_events(days_ahead=1).

Usage:
    uv run test_server.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_DIR = Path(__file__).resolve().parent
PRIVATE_DIR = r"C:\my-private"


async def main() -> int:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(PROJECT_DIR / "server.py")],
        cwd=str(PROJECT_DIR),
        env={**os.environ, "GOOGLE_PRIVATE_DIR": PRIVATE_DIR},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            info = await session.initialize()
            print(f"Connected to server: {info.serverInfo.name}\n")

            tools = (await session.list_tools()).tools
            print(f"Tools ({len(tools)}):")
            for tool in tools:
                first_line = (tool.description or "").strip().splitlines()[0]
                print(f"  - {tool.name}: {first_line}")

            print("\nCalling list_events(days_ahead=1) ...")
            result = await session.call_tool("list_events", {"days_ahead": 1})
            if result.isError:
                print("ERROR:", *(c.text for c in result.content if hasattr(c, "text")))
                return 1
            events = (result.structuredContent or {}).get("result", [])
            print(f"Events in the next 24 hours: {len(events)}")
            for event in events:
                print(f"  - {event['start']} -> {event['end']}  {event['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
