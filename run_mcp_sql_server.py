from __future__ import annotations

"""
Thin launcher for Cursor MCP stdio.

Why this exists:
- Cursor may start stdio servers with an unexpected working directory.
- Running a script located in the workspace root guarantees that the workspace
  root is on sys.path, so `import mcp_sql_server...` works reliably.
"""

from mcp_sql_server.server import main


if __name__ == "__main__":
    main()

