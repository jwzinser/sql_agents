"""
Executor agent: safely runs a single read-only SQL query against shop.db.
Rejects anything that isn't a plain SELECT statement.
"""

import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

DB_PATH = Path(__file__).parent / "shop.db"

# Statements that must never reach the database, even if they show up after
# a SELECT (e.g. stacked statements separated by ';').
FORBIDDEN_KEYWORDS = (
    "insert", "update", "delete", "drop", "alter",
    "create", "attach", "detach", "pragma", "replace", "vacuum",
)


@dataclass
class QueryResult:
    sql: str
    ok: bool
    columns: List[str] = field(default_factory=list)
    rows: List[Tuple] = field(default_factory=list)
    error: Optional[str] = None


def _is_safe(sql: str) -> bool:
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    if len(statements) != 1:
        return False
    lowered = statements[0].lower()
    if not lowered.startswith("select"):
        return False
    return not any(kw in lowered for kw in FORBIDDEN_KEYWORDS)


def executor_agent(sql: str, db_path: Path = DB_PATH) -> QueryResult:
    if not _is_safe(sql):
        return QueryResult(
            sql=sql, ok=False,
            error="Rejected: only a single read-only SELECT statement is allowed.",
        )

    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        columns = [d[0] for d in cur.description] if cur.description else []
        conn.close()
        return QueryResult(sql=sql, ok=True, columns=columns, rows=rows)
    except sqlite3.Error as e:
        return QueryResult(sql=sql, ok=False, error=str(e))


if __name__ == "__main__":
    result = executor_agent("SELECT name, city FROM customers LIMIT 3")
    print(result)
