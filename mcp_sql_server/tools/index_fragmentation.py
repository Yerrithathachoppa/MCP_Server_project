from __future__ import annotations

import logging
from typing import Any

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection
from mcp_sql_server.tools.tables import validate_identifier

logger = logging.getLogger(__name__)


def get_index_fragmentation(
    cfg: SqlServerConfig,
    database: str,
    top_n: int = 5,
    min_page_count: int = 1000,
) -> list[dict[str, Any]]:
    """
    Get top N most fragmented indexes in a database.

    Args:
        database: Database name
        top_n: Number of indexes to return (default 5, max 20)
        min_page_count: Minimum pages to consider (default 1000)
    """
    db = validate_identifier(database, what="database")

    if not isinstance(top_n, int) or top_n < 1 or top_n > 20:
        raise ValueError("top_n must be between 1 and 20")
    if not isinstance(min_page_count, int) or min_page_count < 0:
        raise ValueError("min_page_count must be a non-negative integer")

    query = f"""
SELECT TOP (?)
    OBJECT_SCHEMA_NAME(ips.object_id) AS schema_name,
    OBJECT_NAME(ips.object_id) AS table_name,
    i.name AS index_name,
    i.type_desc AS index_type,
    ROUND(ips.avg_fragmentation_in_percent, 2) AS fragmentation_pct,
    ips.page_count,
    ips.record_count
FROM sys.dm_db_index_physical_stats(DB_ID(), NULL, NULL, NULL, 'LIMITED') AS ips
JOIN sys.indexes AS i
    ON i.object_id = ips.object_id
    AND i.index_id = ips.index_id
WHERE
    ips.index_id > 0
    AND ips.page_count >= ?
    AND ips.avg_fragmentation_in_percent > 0
ORDER BY ips.avg_fragmentation_in_percent DESC;
""".strip()

    with get_connection(cfg, database_override=db) as conn:
        cur = conn.cursor()
        cur.execute(query, (top_n, min_page_count))
        rows = fetchall_dicts(cur)

    out: list[dict[str, Any]] = []
    for r in rows:
        out.append({
            "schema": r.get("schema_name"),
            "table": r.get("table_name"),
            "index_name": r.get("index_name"),
            "index_type": r.get("index_type"),
            "fragmentation_pct": r.get("fragmentation_pct"),
            "page_count": r.get("page_count"),
            "record_count": r.get("record_count"),
        })

    logger.info(
        "get_index_fragmentation: database=%s top_n=%d rows=%d",
        db,
        top_n,
        len(out),
    )
    return out
