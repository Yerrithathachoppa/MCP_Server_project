from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

from mcp_sql_server.config import SqlServerConfig, load_config
from mcp_sql_server.tools.backup import backup_tables as _backup_tables
from mcp_sql_server.tools.error_logs import get_error_logs as _get_error_logs
from mcp_sql_server.tools.index_fragmentation import (
    get_index_fragmentation as _get_index_fragmentation,
)
from mcp_sql_server.tools.job_schedules import get_job_schedules as _get_job_schedules
from mcp_sql_server.tools.job_status import sql_job_status as _sql_job_status
from mcp_sql_server.tools.long_running_jobs import (
    get_long_running_jobs as _get_long_running_jobs,
)
from mcp_sql_server.tools.table_sizes import get_table_sizes as _get_table_sizes
from mcp_sql_server.tools.tables import list_tables as _list_tables


logger = logging.getLogger("mcp_sql_server")


@dataclass(frozen=True)
class AppContext:
    cfg: SqlServerConfig


@asynccontextmanager
async def lifespan(_server: FastMCP) -> AsyncIterator[AppContext]:
    cfg = load_config()
    logger.info(
        "Loaded SQL config. server=%s default_db=%s trusted=%s driver=%s encrypt=%s",
        cfg.server,
        cfg.database,
        cfg.trusted_connection,
        cfg.driver,
        cfg.encrypt,
    )
    yield AppContext(cfg=cfg)


mcp = FastMCP(
    "Local SQL Server Tools",
    instructions=(
        "Safe, predefined DBA utilities for a local SQL Server via pyodbc. "
        "This server does NOT accept arbitrary SQL."
    ),
    json_response=True,
    lifespan=lifespan,
)


def _tool_timing() -> tuple[float, str]:
    start = time.perf_counter()
    return start, f"{int(start * 1000)}"


@mcp.tool()
async def sql_job_status(
    job_name: str | None = None,
    job_name_like: str | None = None,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Get SQL Agent job status from msdb.

    Inputs:
      - job_name (optional): exact match
      - job_name_like (optional): SQL LIKE pattern (e.g. 'Nightly%')
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info(
        "tool_call sql_job_status req=%s job_name=%s job_name_like=%s",
        req,
        job_name,
        job_name_like,
    )
    result = await asyncio.to_thread(_sql_job_status, cfg, job_name, job_name_like)
    logger.info(
        "tool_result sql_job_status req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def list_tables(
    database: str,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[str]:
    """
    List user tables in a database (schema.table).

    Inputs:
      - database (required)
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info("tool_call list_tables req=%s database=%s", req, database)
    result = await asyncio.to_thread(_list_tables, cfg, database)
    logger.info(
        "tool_result list_tables req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def backup_tables(
    database: str,
    tables: list[str],
    output_folder_path: str,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[str]:
    """
    Export table data to CSV + generate a basic CREATE TABLE schema script.

    Inputs:
      - database (required)
      - tables (required): list of 'schema.table' (schema optional; defaults to dbo)
      - output_folder_path (required): directory for outputs
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info(
        "tool_call backup_tables req=%s database=%s tables=%d output_folder_path=%s",
        req,
        database,
        len(tables) if isinstance(tables, list) else -1,
        output_folder_path,
    )
    result = await asyncio.to_thread(
        _backup_tables, cfg, database, tables, output_folder_path
    )
    logger.info(
        "tool_result backup_tables req=%s files=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def error_logs(
    log_number: int = 0,
    max_rows: int = 100,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Read SQL Server error log entries.

    Inputs:
      - log_number (optional): 0=current, 1=previous, etc. (max 6)
      - max_rows (optional): limit rows returned (default 100, max 500)
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info("tool_call error_logs req=%s log_number=%d", req, log_number)
    result = await asyncio.to_thread(_get_error_logs, cfg, log_number, max_rows)
    logger.info(
        "tool_result error_logs req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def job_schedules(
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Get SQL Agent job schedules with frequency details (daily, every N minutes, etc.).
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info("tool_call job_schedules req=%s", req)
    result = await asyncio.to_thread(_get_job_schedules, cfg)
    logger.info(
        "tool_result job_schedules req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def long_running_jobs(
    threshold_minutes: int = 60,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Get SQL Agent jobs currently running longer than threshold.

    Inputs:
      - threshold_minutes (optional): minimum runtime in minutes (default 60 = 1 hour)
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info(
        "tool_call long_running_jobs req=%s threshold=%d", req, threshold_minutes
    )
    result = await asyncio.to_thread(_get_long_running_jobs, cfg, threshold_minutes)
    logger.info(
        "tool_result long_running_jobs req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def index_fragmentation(
    database: str,
    top_n: int = 5,
    min_page_count: int = 1000,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Get top N most fragmented indexes in a database.

    Inputs:
      - database (required)
      - top_n (optional): number of indexes to return (default 5, max 20)
      - min_page_count (optional): minimum pages to consider (default 1000)
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info(
        "tool_call index_fragmentation req=%s database=%s top_n=%d",
        req,
        database,
        top_n,
    )
    result = await asyncio.to_thread(
        _get_index_fragmentation, cfg, database, top_n, min_page_count
    )
    logger.info(
        "tool_result index_fragmentation req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


@mcp.tool()
async def table_sizes(
    database: str,
    top_n: int = 5,
    ctx: Context[ServerSession, AppContext] | None = None,
) -> list[dict]:
    """
    Get top N largest tables in a database by total size.

    Inputs:
      - database (required)
      - top_n (optional): number of tables to return (default 5, max 50)
    """
    start, req = _tool_timing()
    cfg = ctx.request_context.lifespan_context.cfg if ctx else load_config()
    logger.info("tool_call table_sizes req=%s database=%s top_n=%d", req, database, top_n)
    result = await asyncio.to_thread(_get_table_sizes, cfg, database, top_n)
    logger.info(
        "tool_result table_sizes req=%s rows=%d elapsed_ms=%d",
        req,
        len(result),
        int((time.perf_counter() - start) * 1000),
    )
    return result


def main() -> None:
    # IMPORTANT: logging must go to stderr to avoid corrupting stdio MCP messages.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
