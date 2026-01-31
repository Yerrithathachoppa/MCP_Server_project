from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection

logger = logging.getLogger(__name__)


def _validate_job_filter(value: str, *, what: str, allow_like: bool) -> str:
    v = value.strip()
    if not v:
        raise ValueError(f"{what} cannot be empty")
    if len(v) > 256:
        raise ValueError(f"{what} is too long")
    # Basic hard-blocks to avoid obvious SQL injection payloads.
    # (We also use parameterization.)
    for bad in [";", "--", "/*", "*/", "\n", "\r", "\x00"]:
        if bad in v:
            raise ValueError(f"{what} contains an invalid sequence")
    if not allow_like and any(ch in v for ch in ["%", "_"]):
        raise ValueError(f"{what} must not contain SQL LIKE wildcards")
    return v


def _parse_run_datetime(run_date: int | None, run_time: int | None) -> str | None:
    if not run_date or not run_time:
        return None
    try:
        date_str = f"{int(run_date):08d}"
        time_str = f"{int(run_time):06d}"
        dt = datetime.strptime(date_str + time_str, "%Y%m%d%H%M%S")
        return dt.isoformat(sep=" ")
    except Exception:
        return None


def _parse_duration(run_duration: int | None) -> str | None:
    if run_duration is None:
        return None
    try:
        d = int(run_duration)
        h = d // 10000
        m = (d // 100) % 100
        s = d % 100
        return f"{h:02d}:{m:02d}:{s:02d}"
    except Exception:
        return None


def _map_outcome(run_status: int | None) -> str | None:
    if run_status is None:
        return None
    return {
        0: "Failed",
        1: "Succeeded",
        2: "Retry",
        3: "Canceled",
        4: "In Progress",
    }.get(int(run_status), f"Unknown({run_status})")


def sql_job_status(
    cfg: SqlServerConfig,
    job_name: str | None = None,
    job_name_like: str | None = None,
) -> list[dict[str, Any]]:
    """
    Returns SQL Agent job status information from msdb.
    Only supports safe, parameterized filtering by job name / LIKE pattern.
    """
    job_name_v = None
    if job_name is not None:
        job_name_v = _validate_job_filter(job_name, what="job_name", allow_like=False)
    job_like_v = None
    if job_name_like is not None:
        job_like_v = _validate_job_filter(
            job_name_like, what="job_name_like", allow_like=True
        )

    where: list[str] = []
    params: list[Any] = []
    if job_name_v is not None:
        where.append("j.name = ?")
        params.append(job_name_v)
    if job_like_v is not None:
        where.append("j.name LIKE ?")
        params.append(job_like_v)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    # Note: sysjobactivity is tied to an agent session; we use the latest session_id.
    query = f"""
;WITH last_session AS (
  SELECT MAX(session_id) AS session_id
  FROM msdb.dbo.syssessions
),
activity AS (
  SELECT
    ja.job_id,
    ja.start_execution_date,
    ja.stop_execution_date
  FROM msdb.dbo.sysjobactivity AS ja
  JOIN last_session AS s
    ON ja.session_id = s.session_id
),
last_hist AS (
  SELECT
    h.job_id,
    MAX(h.instance_id) AS last_instance_id
  FROM msdb.dbo.sysjobhistory AS h
  WHERE h.step_id = 0
  GROUP BY h.job_id
)
SELECT
  j.name AS job_name,
  CASE
    WHEN a.start_execution_date IS NOT NULL
     AND a.stop_execution_date IS NULL
    THEN CAST(1 AS bit)
    ELSE CAST(0 AS bit)
  END AS is_running,
  h.run_date,
  h.run_time,
  h.run_status,
  h.run_duration
FROM msdb.dbo.sysjobs AS j
LEFT JOIN activity AS a
  ON a.job_id = j.job_id
LEFT JOIN last_hist AS lh
  ON lh.job_id = j.job_id
LEFT JOIN msdb.dbo.sysjobhistory AS h
  ON h.instance_id = lh.last_instance_id
{where_sql}
ORDER BY j.name;
""".strip()

    with get_connection(cfg, database_override="msdb") as conn:
        cur = conn.cursor()
        cur.execute(query, params)
        rows = fetchall_dicts(cur)

    out: list[dict[str, Any]] = []
    for r in rows:
        out.append(
            {
                "job_name": r.get("job_name"),
                "is_running": (
                    bool(r.get("is_running"))
                    if r.get("is_running") is not None
                    else False
                ),
                "last_run_time": _parse_run_datetime(
                    r.get("run_date"), r.get("run_time")
                ),
                "last_outcome": _map_outcome(r.get("run_status")),
                "last_duration": _parse_duration(r.get("run_duration")),
            }
        )

    logger.info(
        "sql_job_status: job_name=%s job_name_like=%s rows=%d",
        job_name_v,
        job_like_v,
        len(out),
    )
    return out
