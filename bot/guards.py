"""Runtime guardrails: checks on the question before any model call, on each query before it runs, and on the answer
before the user sees it. The read-only database login is the real protection; these checks fail fast and tell the model why."""

import re

from bot.config import MAX_QUESTION_CHARS
from bot.llm import OmsAnswer

# Words a read-only query never needs, matched as whole words without case.
FORBIDDEN_WORDS = (
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "merge", "grant", "revoke", "attach", "pragma", "call", "exec",
)  # fmt: skip


def check_question(question: str) -> str | None:
    """The message for the user when the question is blocked, else None."""
    if not question.strip():
        return "Please type a question."
    if len(question) > MAX_QUESTION_CHARS:
        return f"Your question is too long. Please keep it under {MAX_QUESTION_CHARS} characters."
    return None


def check_sql(sql: str) -> str | None:
    """A message for the model when the query is not one read-only SELECT, else None."""
    text = sql.strip().rstrip(";").strip()
    if not text:
        return "The query is empty."
    if ";" in text:
        return "Send one statement only."
    words = re.findall(r"[a-z_]+", text.lower())
    if not words or words[0] not in ("select", "with"):
        return "Only SELECT queries are allowed."
    for word in words:
        if word in FORBIDDEN_WORDS:
            return f"The query uses '{word}'. Only read-only queries are allowed."
    return None


def check_answer(answer: OmsAnswer, used_data: bool) -> tuple[str, ...]:
    """Output checks. An empty result means the answer is safe to show."""
    if answer.answered and not used_data:
        return ("The answer is not backed by a query result.",)
    return ()
