"""Stand-ins for the chat model and for Sterling, so the agent and the graph run without AWS or Tapestry access."""

import sqlite3
from collections.abc import Sequence
from itertools import count
from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import PrivateAttr

from bot.agent import build_agent
from bot.llm import OmsAnswer
from bot.state import Deps
from bot.sterling import Sterling
from bot.tools import TOOLS

CALL_IDS = count(1)  # every tool call gets its own id, as the API gives them
USAGE = {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120}

FAKE_ORDERS = (
    ("O1", "Shipped", "2026-12-01", "NODE_EAST"),
    ("O2", "Shipped", "2026-12-02", "NODE_EAST"),
    ("O3", "Scheduled", "2026-12-03", "NODE_WEST"),
    ("O4", "Cancelled", "2026-12-03", "NODE_WEST"),
    ("O5", "Created", "2026-12-04", "NODE_EAST"),
)


class FakeChatModel(BaseChatModel):
    """Each model call returns, or raises, the next item in `replies`."""

    replies: list = []
    _replies: Any = PrivateAttr()
    _seen: list = PrivateAttr(default_factory=list)

    def model_post_init(self, context: Any) -> None:
        self._replies = iter(self.replies)

    @property
    def _llm_type(self) -> str:
        return "fake"

    @property
    def seen(self) -> list[list[BaseMessage]]:
        """The messages each model call was given, in order."""
        return self._seen

    def bind_tools(self, tools: Sequence, **kwargs: Any) -> "FakeChatModel":
        return self

    def _generate(self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **kwargs: Any) -> ChatResult:
        self._seen.append(list(messages))
        reply = next(self._replies)
        if isinstance(reply, Exception):
            raise reply
        return ChatResult(generations=[ChatGeneration(message=reply)])


def ask_sql(query: str) -> AIMessage:
    """A model reply that calls run_sql."""
    return tool_reply(name="run_sql", args={"query": query})


def final(answer: OmsAnswer) -> AIMessage:
    """The model's last reply: the answer form, sent the way the agent's structured output expects."""
    return tool_reply(name=OmsAnswer.__name__, args=answer.model_dump())


def answer(text: str = "There are 2 shipped orders.") -> OmsAnswer:
    return OmsAnswer(answered=True, answer=text)


def decline(text: str = "The tables don't hold that data.") -> OmsAnswer:
    return OmsAnswer(answered=False, answer=text)


def tool_reply(name: str, args: dict) -> AIMessage:
    tool_call = {"name": name, "args": args, "id": f"call_{next(CALL_IDS)}", "type": "tool_call"}
    return AIMessage("", tool_calls=[tool_call], usage_metadata=USAGE)


def make_fake_sterling(folder: Path) -> Sterling:
    """A SQLite file with a few made-up orders, shaped like the tables in bot/prompts/tables.md."""
    database = folder / "fake_sterling.db"
    connection = sqlite3.connect(database)
    connection.execute("CREATE TABLE ORDERS (order_no TEXT, status TEXT, order_date TEXT, ship_node TEXT)")
    connection.executemany("INSERT INTO ORDERS VALUES (?, ?, ?, ?)", FAKE_ORDERS)
    connection.commit()
    connection.close()
    return Sterling(database=str(database))


def make_fake_deps(replies: Sequence, folder: Path) -> tuple[Deps, FakeChatModel]:
    """The real agent and tools, with a fake model and the fake Sterling behind them."""
    model = FakeChatModel(replies=list(replies))
    agent = build_agent(model=model, tools=TOOLS)
    return Deps(agent=agent, sterling=make_fake_sterling(folder=folder)), model
