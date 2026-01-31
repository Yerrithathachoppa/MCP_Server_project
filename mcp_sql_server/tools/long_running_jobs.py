from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection

logger = logging.getLogger(__name__)


def get_long_running_jobs(
    cfg: SqlServerConfig,
    threshold_minutes: int = 60,
) -> list[dict[str, Any]]:
    """
    Get SQL Agent jobs currently running longer than threshold_minutes.

    Args:
        threshold_minutes: Minimum runtime in minutes (default 60 = 1 hour)
    """
    if not isinstance(threshold_minutes, int) or threshold_minutes < 1:
        raise ValueError("threshold_minutes must be a positive integer")
    if threshold_minutes > 1440:  # 24 hours max
        raise ValueError("threshold_minutes must be <= 1440 (24 hours)")

    query = """
;WITH last_session AS (
    SELECT MAX(session_id) AS session_id
    FROM msdb.dbo.syssessions
)
SELECT
    j.name AS job_name,
    ja.start_execution_date,
    DATEDIFF(MINUTE, ja.start_execution_date, GETDATE()) AS running_minutes
FROM msdb.dbo.sysjobactivity AS ja
JOIN last_session AS s
    ON ja.session_id = s.session_id
JOIN msdb.dbo.sysjobs AS j
    ON j.job_id = ja.job_id
WHERE
    ja.start_execution_date IS NOT NULL
    AND ja.stop_execution_date IS NULL
    AND DATEDIFF(MINUTE, ja.start_execution_date, GETDATE()) >= ?
ORDER BY running_minutes DESC;
""".strip()

    with get_connection(cfg, database_override="msdb") as conn:
        cur = conn.cursor()
        cur.execute(query, (threshold_minutes,))
        rows = fetchall_dicts(cur)

    out: list[dict[str, Any]] = []
    for r in rows:
        start_date = r.get("start_execution_date")
        if isinstance(start_date, datetime):
            start_date = start_date.isoformat(sep=" ")
        running_mins = r.get("running_minutes") or 0
        hours = int(running_mins) // 60
        mins = int(running_mins) % 60
        out.append({
            "job_name": r.get("job_name"),
            "start_time": start_date,
            "running_minutes": running_mins,
            "running_duration": f"{hours}h {mins}m",
        })

    logger.info(
        "get_long_running_jobs: threshold=%d rows=%d",
        threshold_minutes,
        len(out),
    )
    return out
