# MCP SQL Server Tools

A **Model Context Protocol (MCP)** server that provides safe, predefined DBA utilities for interacting with Microsoft SQL Server through AI assistants like [Cursor](https://cursor.com).

![MCP + SQL Server](https://img.shields.io/badge/MCP-SQL%20Server-blue)
![Python 3.10+](https://img.shields.io/badge/Python-3.10+-green)
![License MIT](https://img.shields.io/badge/License-MIT-yellow)

## Overview

This project demonstrates how to build a **local MCP server** that connects AI coding assistants to your SQL Server database with:

- **Safe, predefined queries** - No arbitrary SQL execution
- **Input validation** - Protection against SQL injection
- **DBA-focused tools** - Job monitoring, backup, diagnostics
- **Cursor IDE integration** - Seamless AI-assisted database management

## Features

### 8 DBA Tools

| Tool | Description |
|------|-------------|
| `list_tables` | List all tables in a database |
| `table_sizes` | Get top N largest tables by size |
| `backup_tables` | Export table data to CSV with schema scripts |
| `sql_job_status` | Check SQL Agent job status and history |
| `job_schedules` | View job scheduling details |
| `long_running_jobs` | Find jobs running longer than threshold |
| `error_logs` | Read SQL Server error log entries |
| `index_fragmentation` | Check index fragmentation levels |

### Sample Database

Includes a realistic **Logistics/ERP** sample database with 3 projects:

1. **Customer Migration** - Customer master, POS details, migration staging, mapping rules
2. **Supplier Management** - Supplier master, products catalog
3. **Inventory & Transactions** - Orders, inventory, GRN, non-conformance reports

## Architecture

```
┌─────────────────┐     stdio      ┌──────────────────┐     pyodbc     ┌─────────────┐
│   Cursor IDE    │◄──────────────►│  MCP Server      │◄──────────────►│  SQL Server │
│   (AI Client)   │                │  (Python/FastMCP)│                │  (Local)    │
└─────────────────┘                └──────────────────┘                └─────────────┘
```

## Project Structure

```
mcp_sql_server/
├── server.py              # MCP server entry point
├── config.py              # Configuration from environment variables
├── db/
│   ├── __init__.py
│   └── connection.py      # Database connection utilities
├── tools/
│   ├── __init__.py
│   ├── tables.py          # list_tables tool
│   ├── backup.py          # backup_tables tool
│   ├── job_status.py      # sql_job_status tool
│   ├── job_schedules.py   # job_schedules tool
│   ├── long_running_jobs.py
│   ├── error_logs.py
│   ├── index_fragmentation.py
│   └── table_sizes.py
├── requirements.txt
└── _smoketest.py          # Client-side test script

sql_scripts/               # Database setup scripts
├── setup_database.py      # Create tables & load sample data
└── check_tables.py        # Verify database setup

.cursor/
└── mcp.json               # Cursor MCP configuration
```

## Quick Start

### Prerequisites

- Python 3.10+
- Microsoft SQL Server (local instance)
- ODBC Driver 18 for SQL Server
- Cursor IDE

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/mcp-sql-server.git
   cd mcp-sql-server
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r mcp_sql_server/requirements.txt
   ```

4. **Configure Cursor**
   
   Copy `.cursor/mcp.json` to your workspace and update the paths:
   ```json
   {
     "mcpServers": {
       "local-sqlserver": {
         "type": "stdio",
         "command": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
         "args": ["-u", "${workspaceFolder}\\run_mcp_sql_server.py"],
         "autoApprove": ["list_tables", "sql_job_status", "table_sizes"],
         "env": {
           "SQL_SERVER": "localhost",
           "SQL_DATABASE": "master",
           "SQL_TRUSTED_CONNECTION": "true",
           "SQL_DRIVER": "ODBC Driver 18 for SQL Server",
           "SQL_TRUST_SERVER_CERTIFICATE": "true"
         }
       }
     }
   }
   ```

5. **Reload Cursor** - Use `Developer: Reload Window` command

### Setup Sample Database

```bash
python sql_scripts/setup_database.py
```

This creates 12 tables with sample logistics/ERP data in the `test` database.

## Configuration

Environment variables for SQL Server connection:

| Variable | Description | Default |
|----------|-------------|---------|
| `SQL_SERVER` | Server hostname | (required) |
| `SQL_DATABASE` | Default database | `master` |
| `SQL_USER` | SQL login username | - |
| `SQL_PASSWORD` | SQL login password | - |
| `SQL_TRUSTED_CONNECTION` | Use Windows auth | `false` |
| `SQL_DRIVER` | ODBC driver name | `ODBC Driver 18 for SQL Server` |
| `SQL_ENCRYPT` | Encrypt connection | `true` |
| `SQL_TRUST_SERVER_CERTIFICATE` | Trust self-signed certs | `false` |

## Usage Examples

Once configured, ask Cursor AI to interact with your database:

```
"List all tables in the test database"

"Show me the top 5 largest tables"

"What's the status of SQL Agent jobs?"

"Check index fragmentation in the test database"

"Backup the customer_master table to C:\backups"
```

## Testing

### Smoke Test (without Cursor)

```bash
python -m mcp_sql_server._smoketest test
```

### Verify Tables

```bash
python sql_scripts/check_tables.py
```

## Security

This MCP server is designed with security in mind:

- **No arbitrary SQL** - Only predefined, parameterized queries
- **Input validation** - All identifiers validated against strict regex
- **No credential exposure** - Uses environment variables
- **Limited scope** - Read-only operations (except backup export)

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## License

MIT License - See [LICENSE](LICENSE) for details.

## Resources

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Cursor IDE](https://cursor.com)
- [pyodbc Documentation](https://github.com/mkleehammer/pyodbc)
