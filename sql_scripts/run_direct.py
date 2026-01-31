"""Execute SQL directly to debug."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("SQL_SERVER", "localhost")
os.environ.setdefault("SQL_TRUSTED_CONNECTION", "true")

from mcp_sql_server.config import load_config
from mcp_sql_server.db.connection import get_connection

cfg = load_config()

# Simple test - create one table
sql = """
IF OBJECT_ID('dbo.test_logistics', 'U') IS NOT NULL DROP TABLE dbo.test_logistics;
CREATE TABLE dbo.test_logistics (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name VARCHAR(100)
);
INSERT INTO dbo.test_logistics (name) VALUES ('test1'), ('test2');
SELECT * FROM dbo.test_logistics;
"""

with get_connection(cfg, database_override="test") as conn:
    conn.autocommit = True
    cur = conn.cursor()
    try:
        cur.execute(sql)
        if cur.description:
            print("Results:", cur.fetchall())
        print("Success!")
    except Exception as e:
        print(f"Error: {e}")
