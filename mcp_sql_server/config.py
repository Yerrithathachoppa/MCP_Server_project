from __future__ import annotations

import os
from dataclasses import dataclass


def _env(name: str, default: str | None = None) -> str | None:
    val = os.environ.get(name)
    if val is None:
        return default
    val = val.strip()
    return val if val else default


def _env_bool(name: str, default: bool = False) -> bool:
    raw = _env(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "t", "yes", "y", "on"}


@dataclass(frozen=True)
class SqlServerConfig:
    server: str
    database: str | None
    user: str | None
    password: str | None
    trusted_connection: bool
    driver: str
    encrypt: bool
    trust_server_certificate: bool
    login_timeout_seconds: int


def load_config() -> SqlServerConfig:
    """
    Configuration via environment variables:
      - SQL_SERVER (required)
      - SQL_DATABASE (optional default database)
      - SQL_USER / SQL_PASSWORD (optional if using trusted connection)
      - SQL_TRUSTED_CONNECTION=true|false (optional)
      - SQL_DRIVER (optional, default: ODBC Driver 18 for SQL Server)
      - SQL_ENCRYPT=true|false (optional, default: true)
      - SQL_TRUST_SERVER_CERTIFICATE=true|false (optional, default: true)
      - SQL_LOGIN_TIMEOUT_SECONDS (optional, default: 15)
    """
    server = _env("SQL_SERVER")
    if not server:
        raise ValueError("Missing required environment variable SQL_SERVER")

    database = _env("SQL_DATABASE")
    user = _env("SQL_USER")
    password = _env("SQL_PASSWORD")

    trusted_connection = _env_bool("SQL_TRUSTED_CONNECTION", default=False)
    if user and password:
        # Explicit SQL auth takes precedence.
        trusted_connection = False
    elif not trusted_connection:
        # If neither SQL auth nor trusted specified, default to trusted for
        # convenience on Windows.
        trusted_connection = True

    driver = _env("SQL_DRIVER", "ODBC Driver 18 for SQL Server")
    driver = driver or "ODBC Driver 18 for SQL Server"
    encrypt = _env_bool("SQL_ENCRYPT", default=True)
    trust_server_certificate = _env_bool("SQL_TRUST_SERVER_CERTIFICATE", default=True)

    timeout_raw = _env("SQL_LOGIN_TIMEOUT_SECONDS", "15")
    try:
        login_timeout_seconds = int(timeout_raw) if timeout_raw is not None else 15
    except ValueError as e:
        raise ValueError("SQL_LOGIN_TIMEOUT_SECONDS must be an integer") from e
    if login_timeout_seconds <= 0 or login_timeout_seconds > 120:
        raise ValueError("SQL_LOGIN_TIMEOUT_SECONDS must be between 1 and 120")

    return SqlServerConfig(
        server=server,
        database=database,
        user=user,
        password=password,
        trusted_connection=trusted_connection,
        driver=driver,
        encrypt=encrypt,
        trust_server_certificate=trust_server_certificate,
        login_timeout_seconds=login_timeout_seconds,
    )
