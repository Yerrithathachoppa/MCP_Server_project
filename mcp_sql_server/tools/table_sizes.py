from __future__ import annotations

import logging
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection
from mcp_sql_server.tools.tables import validate_identifier

logger = logging.getLogger(__name__)


def get_table_sizes(
    cfg: SqlServerConfig,
    database: str,
    top_n: int = 5,
) -> list[dict[str, Any]]:
    """
    Get top N largest tables in a database by total size.

    Args:
        database: Database name
        top_n: Number of tables to return (default 5, max 50)
    """
    db = validate_identifier(database, what="database")

    if not isinstance(top_n, int) or top_n < 1 or top_n > 50:
        raise ValueError("top_n must be between 1 and 50")

    query = f"""
SELECT TOP (?)
    s.name AS schema_name,
    t.name AS table_name,
    p.rows AS row_count,
    SUM(a.total_pages) * 8 AS total_kb,
    SUM(a.used_pages) * 8 AS used_kb,
    (SUM(a.total_pages) - SUM(a.used_pages)) * 8 AS unused_kb
FROM sys.tables AS t
JOIN sys.schemas AS s
    ON s.schema_id = t.schema_id
JOIN sys.indexes AS i
    ON i.object_id = t.object_id
JOIN sys.partitions AS p
    ON p.object_id = i.object_id
    AND p.index_id = i.index_id
JOIN sys.allocation_units AS a
    ON a.container_id = p.partition_id
WHERE
    t.is_ms_shipped = 0
    AND i.index_id <= 1  -- heap or clustered index only
GROUP BY
    s.name,
    t.name,
    p.rows
ORDER BY
    SUM(a.total_pages) DESC;
""".strip()

    with get_connection(cfg, database_override=db) as conn:
        cur = conn.cursor()
        cur.execute(query, (top_n,))
        rows = fetchall_dicts(cur)

    out: list[dict[str, Any]] = []
    for r in rows:
        total_kb = r.get("total_kb") or 0
        total_mb = round(float(total_kb) / 1024, 2)
        used_kb = r.get("used_kb") or 0
        used_mb = round(float(used_kb) / 1024, 2)
        out.append({
            "schema": r.get("schema_name"),
            "table": r.get("table_name"),
            "row_count": r.get("row_count"),
            "total_mb": total_mb,
            "used_mb": used_mb,
            "unused_kb": r.get("unused_kb"),
        })

    logger.info(
        "get_table_sizes: database=%s top_n=%d rows=%d",
        db,
        top_n,
        len(out),
    )
    return out
