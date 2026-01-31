from __future__ import annotations

import logging
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection

logger = logging.getLogger(__name__)


def _format_freq_type(freq_type: int | None) -> str:
    if freq_type is None:
        return "Unknown"
    return {
        1: "Once",
        4: "Daily",
        8: "Weekly",
        16: "Monthly",
        32: "Monthly (relative)",
        64: "SQL Agent Start",
        128: "Idle",
    }.get(int(freq_type), f"Unknown({freq_type})")


def _format_freq_interval(freq_type: int | None, freq_interval: int | None) -> str:
    if freq_interval is None:
        return ""
    interval = int(freq_interval)
    if freq_type == 4:  # Daily
        return f"Every {interval} day(s)"
    if freq_type == 8:  # Weekly
        days = []
        day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        for i, name in enumerate(day_names):
            if interval & (1 << i):
                days.append(name)
        return ", ".join(days) if days else str(interval)
    return str(interval)


def _format_subday(
    freq_subday_type: int | None, freq_subday_interval: int | None
) -> str:
    if freq_subday_type is None or freq_subday_interval is None:
        return "Once"
    subday_type = int(freq_subday_type)
    interval = int(freq_subday_interval)
    if subday_type == 1:
        return "Once"
    if subday_type == 2:
        return f"Every {interval} second(s)"
    if subday_type == 4:
        return f"Every {interval} minute(s)"
    if subday_type == 8:
        return f"Every {interval} hour(s)"
    return f"Subday type {subday_type}, interval {interval}"


def _format_time(time_int: int | None) -> str:
    if time_int is None:
        return ""
    t = int(time_int)
    h = t // 10000
    m = (t // 100) % 100
    s = t % 100
    return f"{h:02d}:{m:02d}:{s:02d}"


def get_job_schedules(cfg: SqlServerConfig) -> list[dict[str, Any]]:
    """
    Get SQL Agent job schedules with frequency details.
    """
    query = """
SELECT
    j.name AS job_name,
    s.name AS schedule_name,
    s.enabled AS schedule_enabled,
    s.freq_type,
    s.freq_interval,
    s.freq_subday_type,
    s.freq_subday_interval,
    s.active_start_time,
    s.active_end_time
FROM msdb.dbo.sysjobs AS j
JOIN msdb.dbo.sysjobschedules AS js
    ON js.job_id = j.job_id
JOIN msdb.dbo.sysschedules AS s
    ON s.schedule_id = js.schedule_id
ORDER BY j.name, s.name;
""".strip()

    with get_connection(cfg, database_override="msdb") as conn:
        cur = conn.cursor()
        cur.execute(query)
        rows = fetchall_dicts(cur)

    out: list[dict[str, Any]] = []
    for r in rows:
        freq_type = r.get("freq_type")
        out.append({
            "job_name": r.get("job_name"),
            "schedule_name": r.get("schedule_name"),
            "enabled": bool(r.get("schedule_enabled")),
            "frequency": _format_freq_type(freq_type),
            "interval": _format_freq_interval(freq_type, r.get("freq_interval")),
            "subday_frequency": _format_subday(
                r.get("freq_subday_type"), r.get("freq_subday_interval")
            ),
            "start_time": _format_time(r.get("active_start_time")),
            "end_time": _format_time(r.get("active_end_time")),
        })

    logger.info("get_job_schedules: rows=%d", len(out))
    return out
