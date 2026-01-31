"""Check tables in test database."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("SQL_SERVER", "localhost")
os.environ.setdefault("SQL_TRUSTED_CONNECTION", "true")

from mcp_sql_server.config import load_config
from mcp_sql_server.db.connection import get_connection

cfg = load_config()
with get_connection(cfg, database_override="test") as conn:
    cur = conn.cursor()
    cur.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME")
    tables = [r[0] for r in cur.fetchall()]
    print(f"Tables in test database ({len(tables)} total):")
    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM [{t}]")
        count = cur.fetchone()[0]
        print(f"  - {t}: {count} rows")
