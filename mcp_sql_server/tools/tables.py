from __future__ import annotations

import logging
import re

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import fetchall_dicts, get_connection

logger = logging.getLogger(__name__)

_IDENT_RE = re.compile(r"^[A-Za-z0-9_@$#]+$")


def validate_identifier(value: str, *, what: str) -> str:
    """
    Very strict identifier validation to prevent SQL injection.
    Adjust the regex if your environment uses broader naming conventions.
    """
    if value is None:
        raise ValueError(f"{what} is required")
    value = value.strip()
    if not value:
        raise ValueError(f"{what} is required")
    if len(value) > 128:
        raise ValueError(f"{what} is too long")
    if not _IDENT_RE.match(value):
        raise ValueError(
            f"{what} contains invalid characters. Allowed: letters, digits, "
            "underscore, @, $, #"
        )
    return value


def parse_schema_table(value: str) -> tuple[str, str]:
    value = value.strip()
    if not value:
        raise ValueError("table name is required")
    if "." in value:
        parts = value.split(".")
        if len(parts) != 2:
            raise ValueError("table must be in format schema.table")
        schema = validate_identifier(parts[0], what="schema")
        table = validate_identifier(parts[1], what="table")
        return schema, table
    # default schema
    return "dbo", validate_identifier(value, what="table")


def quote_ident(ident: str) -> str:
    # still escape brackets defensively
    return "[" + ident.replace("]", "]]") + "]"


def list_tables(cfg: SqlServerConfig, database: str) -> list[str]:
    db = validate_identifier(database, what="database")
    query = """
SELECT
  s.name AS schema_name,
  t.name AS table_name
FROM sys.tables AS t
JOIN sys.schemas AS s
  ON s.schema_id = t.schema_id
WHERE
  t.is_ms_shipped = 0
ORDER BY
  s.name,
  t.name;
""".strip()

    with get_connection(cfg, database_override=db) as conn:
        cur = conn.cursor()
        cur.execute(query)
        rows = fetchall_dicts(cur)

    result = [f"{r['schema_name']}.{r['table_name']}" for r in rows]
    logger.info("list_tables: database=%s rows=%d", db, len(result))
    return result
