"""
Orchestrator: routes a natural-language question through the analytics agent
(drafts SQL) and the executor agent (runs SQL), retrying with the error fed
back to the analytics agent if the query fails.
"""

import sys

from analytics_agent import analytics_agent
from executor_agent import QueryResult, executor_agent

MAX_ATTEMPTS = 3


def orchestrator(question: str) -> str:
    feedback = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        draft = analytics_agent(question, feedback=feedback)
        print(f"[Orchestrator] Attempt {attempt} — analytics agent drafted SQL:\n{draft.sql}\n")

        result = executor_agent(draft.sql)
        if result.ok:
            print(f"[Orchestrator] Executor agent succeeded ({len(result.rows)} rows)")
            return _format(result)

        print(f"[Orchestrator] Executor agent reported an error: {result.error}")
        feedback = result.error

    return f"Gave up after {MAX_ATTEMPTS} attempts. Last error: {feedback}"


def _format(result: QueryResult) -> str:
    if not result.rows:
        return "(no rows)"
    header = " | ".join(result.columns)
    lines = [header, "-" * len(header)]
    lines += [" | ".join(str(v) for v in row) for row in result.rows]
    return "\n".join(lines)


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What are the top 5 customers by total spend?"
    print(f"Question: {question}\n")
    print(orchestrator(question))
