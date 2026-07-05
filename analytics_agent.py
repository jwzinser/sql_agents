"""
Analytics agent: turns a natural-language question into a SQL SELECT query
against the shop.db schema. Does not execute anything itself.
"""

import re
from dataclasses import dataclass
from typing import Optional

from llm import call_llm

SCHEMA = """
customers(id INTEGER PK, name TEXT, email TEXT, city TEXT, signup_date DATE)
products(id INTEGER PK, name TEXT, category TEXT, price REAL)
orders(id INTEGER PK, customer_id INTEGER FK->customers.id, order_date DATE, status TEXT)
order_items(id INTEGER PK, order_id INTEGER FK->orders.id, product_id INTEGER FK->products.id,
            quantity INTEGER, unit_price REAL)
"""

SYSTEM_PROMPT = f"""You are a SQL analytics specialist for a SQLite database with this schema:
{SCHEMA}
Given a natural-language question, write ONE valid SQLite SELECT query that answers it.

Rules:
- Read-only queries only (SELECT ... only, never INSERT/UPDATE/DELETE/DROP/ALTER/PRAGMA).
- Exactly one statement, no trailing semicolon required.
- Reply with ONLY the SQL query. No explanation, no markdown code fences.
"""


@dataclass
class SQLDraft:
    question: str
    sql: str


def _clean_sql(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```sql\s*|^```\s*|```$", "", text, flags=re.MULTILINE).strip()
    return text.rstrip(";").strip()


def analytics_agent(question: str, feedback: Optional[str] = None) -> SQLDraft:
    """Draft a SQL query for `question`. If `feedback` (a previous error) is
    given, ask the model to fix the query instead of starting from scratch."""
    user = f"Question: {question}"
    if feedback:
        user += f"\n\nThe previous query failed with this error, fix it:\n{feedback}"
    raw = call_llm(SYSTEM_PROMPT, user)
    print(raw)
    return SQLDraft(question=question, sql=_clean_sql(raw))


if __name__ == "__main__":
    draft = analytics_agent("What are the top 5 customers by total spend?")
    print(draft.sql)
