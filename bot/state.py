"""What the graph carries: the State each node updates, and the Deps every node shares."""

from dataclasses import dataclass
from typing import TypedDict

from langgraph.graph.state import CompiledStateGraph

from bot.agent import build_agent
from bot.config import AGENT_MODEL
from bot.llm import OmsAnswer, make_chat_model
from bot.sterling import Sterling
from bot.tools import TOOLS


@dataclass(frozen=True)
class ToolCall:
    """A tool the agent asked for, the arguments it chose, and what came back."""

    name: str
    args: dict
    result: str  # the text the model read. Empty when no result came back


class State(TypedDict):
    question: str  # what the user typed
    blocked: str | None  # the message for the user when the question fails an input check
    answer: OmsAnswer | None  # what the agent returned, before any checks. None when it gave no answer
    tool_calls: tuple[ToolCall, ...]  # every tool the agent asked for, in order
    hit_limit: bool  # the agent asked for more than MAX_TOOL_CALLS tools
    problems: tuple[str, ...]  # failed output checks; empty when the answer is safe to show
    reply: str  # the text the user sees


@dataclass(frozen=True, eq=False)
class Deps:
    """The agent and the Sterling connection. Passed as the graph's context."""

    agent: CompiledStateGraph
    sterling: Sterling


def make_deps(database: str) -> Deps:
    agent = build_agent(model=make_chat_model(model=AGENT_MODEL), tools=TOOLS)
    return Deps(agent=agent, sterling=Sterling(database=database))
