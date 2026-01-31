from __future__ import annotations

import csv
import logging
from datetime import datetime
from pathlib import Path

from mcp_sql_server.config import SqlServerConfig
from mcp_sql_server.db.connection import get_connection
from mcp_sql_server.tools.tables import (
    parse_schema_table,
    quote_ident,
    validate_identifier,
)

logger = logging.getLogger(__name__)


def _safe_output_dir(output_folder_path: str) -> Path:
    if output_folder_path is None:
        raise ValueError("output_folder_path is required")
    p = Path(output_folder_path).expanduser()
    # Allow relative paths (relative to current working dir)
    p = p.resolve()
    if p.exists() and not p.is_dir():
        raise ValueError("output_folder_path must be a directory")
    p.mkdir(parents=True, exist_ok=True)
    return p


def _format_sql_type(
    type_name: str,
    max_length: int | None,
    precision: int | None,
    scale: int | None,
) -> str:
    t = (type_name or "").lower()
    if t in {"varchar", "char", "varbinary", "binary"}:
        if max_length is None:
            return type_name
        if int(max_length) == -1:
            return f"{type_name}(max)"
        return f"{type_name}({int(max_length)})"
    if t in {"nvarchar", "nchar"}:
        if max_length is None:
            return type_name
        if int(max_length) == -1:
            return f"{type_name}(max)"
        # sys.columns.max_length is in bytes for (n) types
        return f"{type_name}({int(max_length) // 2})"
    if t in {"decimal", "numeric"}:
        if precision is None or scale is None:
            return type_name
        return f"{type_name}({int(precision)},{int(scale)})"
    if t in {"datetime2", "datetimeoffset", "time"}:
        if scale is None:
            return type_name
        return f"{type_name}({int(scale)})"
    return type_name


def _generate_create_table_script(
    cfg: SqlServerConfig, database: str, schema: str, table: str
) -> str:
    full_name = f"{schema}.{table}"
    obj_name_param = full_name

    col_query = """
SELECT
  c.column_id,
  c.name AS column_name,
  ty.name AS type_name,
  c.max_length,
  c.precision,
  c.scale,
  c.is_nullable,
  c.is_identity,
  ic.seed_value,
  ic.increment_value,
  dc.definition AS default_definition
FROM sys.columns AS c
JOIN sys.types AS ty
  ON c.user_type_id = ty.user_type_id
LEFT JOIN sys.identity_columns AS ic
  ON ic.object_id = c.object_id AND ic.column_id = c.column_id
LEFT JOIN sys.default_constraints AS dc
  ON dc.parent_object_id = c.object_id AND dc.parent_column_id = c.column_id
WHERE c.object_id = OBJECT_ID(?, 'U')
ORDER BY c.column_id;
""".strip()

    pk_query = """
SELECT
  kc.name AS constraint_name,
  col.name AS column_name,
  ic.key_ordinal
FROM sys.key_constraints AS kc
JOIN sys.index_columns AS ic
  ON ic.object_id = kc.parent_object_id
 AND ic.index_id = kc.unique_index_id
JOIN sys.columns AS col
  ON col.object_id = ic.object_id
 AND col.column_id = ic.column_id
WHERE kc.parent_object_id = OBJECT_ID(?, 'U')
  AND kc.type = 'PK'
ORDER BY ic.key_ordinal;
""".strip()

    with get_connection(cfg, database_override=database) as conn:
        cur = conn.cursor()
        cur.execute(col_query, (obj_name_param,))
        cols = cur.fetchall()

        cur.execute(pk_query, (obj_name_param,))
        pk_rows = cur.fetchall()

    if not cols:
        raise ValueError(f"Table not found: {database}.{full_name}")

    q_schema = quote_ident(schema)
    q_table = quote_ident(table)

    lines: list[str] = []
    lines.append(f"CREATE TABLE {q_schema}.{q_table} (")

    col_lines: list[str] = []
    for row in cols:
        # pyodbc rows are tuples; access by index according to select list
        (
            _column_id,
            column_name,
            type_name,
            max_length,
            precision,
            scale,
            is_nullable,
            is_identity,
            seed_value,
            increment_value,
            default_definition,
        ) = row

        col_def = (
            f"  {quote_ident(str(column_name))} "
            f"{_format_sql_type(str(type_name), max_length, precision, scale)}"
        )

        if bool(is_identity):
            # seed/increment can be Decimal-like; cast to int where possible
            try:
                seed_i = int(seed_value) if seed_value is not None else 1
            except Exception:
                seed_i = 1
            try:
                inc_i = int(increment_value) if increment_value is not None else 1
            except Exception:
                inc_i = 1
            col_def += f" IDENTITY({seed_i},{inc_i})"

        if default_definition is not None:
            col_def += f" DEFAULT {str(default_definition).strip()}"

        col_def += " NULL" if bool(is_nullable) else " NOT NULL"
        col_lines.append(col_def)

    # Primary key (if present)
    if pk_rows:
        pk_name = str(pk_rows[0][0])
        pk_cols = ", ".join(quote_ident(str(r[1])) for r in pk_rows)
        col_lines.append(
            f"  CONSTRAINT {quote_ident(pk_name)} PRIMARY KEY ({pk_cols})"
        )

    # join with commas
    for i, line in enumerate(col_lines):
        suffix = "," if i < len(col_lines) - 1 else ""
        lines.append(line + suffix)

    lines.append(");")
    lines.append("GO")
    return "\n".join(lines) + "\n"


def backup_tables(
    cfg: SqlServerConfig,
    database: str,
    tables: list[str],
    output_folder_path: str,
) -> list[str]:
    db = validate_identifier(database, what="database")
    if not isinstance(tables, list) or not tables:
        raise ValueError("tables must be a non-empty list of table names")
    if len(tables) > 50:
        raise ValueError("Refusing to back up more than 50 tables in one call")

    out_dir = _safe_output_dir(output_folder_path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_files: list[Path] = []

    # Schema script (single file for all tables)
    schema_file = out_dir / f"schema_{db}_{timestamp}.sql"
    with schema_file.open("w", encoding="utf-8") as sf:
        sf.write(f"USE {quote_ident(db)};\nGO\n\n")
        for t in tables:
            schema, table = parse_schema_table(str(t))
            sf.write(f"-- {schema}.{table}\n")
            sf.write(_generate_create_table_script(cfg, db, schema, table))
            sf.write("\n")
    output_files.append(schema_file)

    # Data exports
    with get_connection(cfg, database_override=db) as conn:
        cur = conn.cursor()

        for t in tables:
            schema, table = parse_schema_table(str(t))
            q = f"SELECT * FROM {quote_ident(schema)}.{quote_ident(table)};"

            csv_path = out_dir / f"{schema}.{table}_{timestamp}.csv"
            with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                cur.execute(q)

                # header
                header = [d[0] for d in cur.description] if cur.description else []
                writer.writerow(header)

                # stream rows
                while True:
                    rows = cur.fetchmany(1000)
                    if not rows:
                        break
                    for row in rows:
                        writer.writerow(list(row))

            output_files.append(csv_path)

    file_list = [str(p) for p in output_files]
    logger.info(
        "backup_tables: database=%s tables=%d out_dir=%s files=%d",
        db,
        len(tables),
        str(out_dir),
        len(file_list),
    )
    return file_list
