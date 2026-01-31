from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection

logger = logging.getLogger(__name__)


def get_error_logs(
    cfg: SqlServerConfig,
    log_number: int = 0,
    max_rows: int = 100,
) -> list[dict[str, Any]]:
    """
    Read SQL Server error log entries.

    Args:
        log_number: 0 = current, 1 = previous, etc. (max 6)
        max_rows: Limit number of rows returned (max 500)
    """
    # Validate inputs
    if not isinstance(log_number, int) or log_number < 0 or log_number > 6:
        raise ValueError("log_number must be between 0 and 6")
    if not isinstance(max_rows, int) or max_rows < 1 or max_rows > 500:
        raise ValueError("max_rows must be between 1 and 500")

    # Use sp_readerrorlog (safe, no arbitrary SQL)
    query = f"""
EXEC sp_readerrorlog @p1 = ?, @p2 = 1;
""".strip()

    with get_connection(cfg, database_override="master") as conn:
        cur = conn.cursor()
        cur.execute(query, (log_number,))
        rows = fetchall_dicts(cur)

    # Filter to only error/warning entries and limit
    out: list[dict[str, Any]] = []
    for r in rows[:max_rows]:
        log_date = r.get("LogDate")
        if isinstance(log_date, datetime):
            log_date = log_date.isoformat(sep=" ")
        out.append({
            "log_date": log_date,
            "process_info": r.get("ProcessInfo"),
            "text": r.get("Text"),
        })

    logger.info("get_error_logs: log_number=%d rows=%d", log_number, len(out))
    return out
