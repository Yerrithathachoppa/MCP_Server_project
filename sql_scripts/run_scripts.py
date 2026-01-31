"""Execute SQL scripts to create tables and load sample data."""
from __future__ import annotations

import os
import sys

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("SQL_SERVER", "localhost")
os.environ.setdefault("SQL_TRUSTED_CONNECTION", "true")

from mcp_sql_server.config import load_config
from mcp_sql_server.db.connection import get_connection


def run_script(cfg, script_path: str) -> None:
    print(f"\n{'='*60}")
    print(f"Running: {os.path.basename(script_path)}")
    print('='*60)
    
    with open(script_path, "r", encoding="utf-8") as f:
        sql = f.read()
    
    # Split by GO statements (handle various formats)
    import re
    batches = [b.strip() for b in re.split(r'\nGO\s*\n|\nGO\s*$|^GO\s*\n', sql, flags=re.IGNORECASE | re.MULTILINE) if b.strip()]
    
    with get_connection(cfg, database_override="test") as conn:
        conn.autocommit = True
        cursor = conn.cursor()
        
        for i, batch in enumerate(batches, 1):
            if not batch or batch.startswith("--"):
                continue
            try:
                cursor.execute(batch)
                # Check for result sets (from SELECT statements)
                while True:
                    try:
                        if cursor.description:
                            cols = [c[0] for c in cursor.description]
                            rows = cursor.fetchall()
                            if rows:
                                print(f"\n{cols}")
                                for row in rows[:10]:
                                    print(list(row))
                        if not cursor.nextset():
                            break
                    except:
                        break
            except Exception as e:
                print(f"Batch {i} error: {e}")
        
        print(f"\n[OK] Script completed")


def main():
    cfg = load_config()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    scripts = [
        os.path.join(script_dir, "001_create_logistics_tables.sql"),
        os.path.join(script_dir, "002_load_sample_data.sql"),
    ]
    
    for script in scripts:
        if os.path.exists(script):
            run_script(cfg, script)
        else:
            print(f"Script not found: {script}")


if __name__ == "__main__":
    main()
