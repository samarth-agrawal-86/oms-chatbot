"""The agent's one data tool, and the context every tool reads. The query is checked before it runs, and a refused or
failed query comes back as an error text the model can act on."""

import json
from dataclasses import dataclass

from langchain.tools import ToolRuntime, tool

from bot import guards
from bot.config import MAX_ROWS
from bot.sterling import QueryFailed, Sterling


@dataclass(frozen=True)
class AgentContext:
    """What every tool can read for one run. Set by the session, never by the model."""

    sterling: Sterling


@tool
def run_sql(query: str, runtime: ToolRuntime[AgentContext]) -> str:
    """Runs one read-only SELECT on the Sterling data and returns the columns and rows as JSON. Use the tables
    described in the system prompt. Returns at most 200 rows, so aggregate in SQL (COUNT, SUM, GROUP BY) for totals."""
    problem = guards.check_sql(sql=query)
    if problem:
        return f"Error: {problem}"
    try:
        result = runtime.context.sterling.run_query(sql=query, max_rows=MAX_ROWS)
    except QueryFailed as error:
        return f"Error: the database rejected the query: {error}"
    return json.dumps({"columns": result.columns, "rows": result.rows, "truncated": result.truncated}, default=str)
