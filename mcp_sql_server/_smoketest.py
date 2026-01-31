from __future__ import annotations

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    database = os.environ.get("MCP_SMOKETEST_DB")
    if not database:
        database = sys.argv[1] if len(sys.argv) > 1 else "test"

    server_params = StdioServerParameters(
        command=os.environ.get(
            "MCP_SMOKETEST_PYTHON",
            r"C:\Workspace1\DBA_Tasks\.venv\Scripts\python.exe",
        ),
        args=["-m", "mcp_sql_server.server"],
        env={
            "PYTHONPATH": r"C:\Workspace1\DBA_Tasks",
            "SQL_SERVER": os.environ.get("SQL_SERVER", "localhost"),
            "SQL_TRUSTED_CONNECTION": os.environ.get("SQL_TRUSTED_CONNECTION", "true"),
            "SQL_DATABASE": os.environ.get("SQL_DATABASE", ""),
        },
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            result = await session.call_tool("list_tables", arguments={"database": database})
            print(
                f"list_tables({database}) structuredContent:",
                result.structuredContent,
            )


if __name__ == "__main__":
    asyncio.run(main())

