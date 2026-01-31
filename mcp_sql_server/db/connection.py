from __future__ import annotations

import contextlib
import logging
from typing import Any, Iterable, Iterator

import pyodbc

from mcp_sql_server.config import SqlServerConfig

logger = logging.getLogger(__name__)


def _build_connection_string(
    cfg: SqlServerConfig, database_override: str | None = None
) -> str:
    database = database_override or cfg.database
    parts: list[str] = [
        f"DRIVER={{{cfg.driver}}}",
        f"SERVER={cfg.server}",
    ]
    if database:
        parts.append(f"DATABASE={database}")

    if cfg.trusted_connection:
        # Windows integrated authentication
        parts.append("Trusted_Connection=yes")
    else:
        if not cfg.user or not cfg.password:
            raise ValueError(
                "SQL_USER and SQL_PASSWORD are required when not using trusted connection"
            )
        parts.append(f"UID={cfg.user}")
        parts.append(f"PWD={cfg.password}")

    # Common TLS defaults (ODBC 18 defaults to Encrypt=yes; keep configurable)
    parts.append(f"Encrypt={'yes' if cfg.encrypt else 'no'}")
    parts.append(
        f"TrustServerCertificate={'yes' if cfg.trust_server_certificate else 'no'}"
    )

    # Keep tool calls responsive
    parts.append(f"Connection Timeout={cfg.login_timeout_seconds}")

    return ";".join(parts) + ";"


@contextlib.contextmanager
def get_connection(
    cfg: SqlServerConfig, database_override: str | None = None
) -> Iterator[pyodbc.Connection]:
    """
    Returns a new pyodbc connection (caller owns scope).
    """
    conn_str = _build_connection_string(cfg, database_override=database_override)
    logger.debug(
        "Opening SQL connection. server=%s db=%s trusted=%s",
        cfg.server,
        database_override or cfg.database,
        cfg.trusted_connection,
    )
    conn = pyodbc.connect(conn_str)
    try:
        yield conn
    finally:
        try:
            conn.close()
        except Exception:
            logger.exception("Failed to close SQL connection")


def fetchall_dicts(cursor: pyodbc.Cursor) -> list[dict[str, Any]]:
    cols = [c[0] for c in cursor.description] if cursor.description else []
    out: list[dict[str, Any]] = []
    for row in cursor.fetchall():
        out.append({cols[i]: row[i] for i in range(len(cols))})
    return out


def chunked(iterable: Iterable[Any], chunk_size: int) -> Iterator[list[Any]]:
    buf: list[Any] = []
    for item in iterable:
        buf.append(item)
        if len(buf) >= chunk_size:
            yield buf
            buf = []
    if buf:
        yield buf
