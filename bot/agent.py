"""The agent: LangChain's ready-made tool loop, with a limit on tool calls."""

from collections.abc import Sequence

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph

from bot.config import MAX_TOOL_CALLS
from bot.llm import OmsAnswer, load_prompt
from bot.tools import AgentContext

SYSTEM_PROMPT = load_prompt("agent.md") + "\n" + load_prompt("tables.md")


def build_agent(model: BaseChatModel, tools: Sequence[BaseTool]) -> CompiledStateGraph:
    """The model calls tools until it fills an OmsAnswer. A run that asks for more than MAX_TOOL_CALLS tools
    ends with no answer, and the graph shows the fallback."""
    return create_agent(
        model=model,
        tools=list(tools),
        system_prompt=SYSTEM_PROMPT,
        response_format=ToolStrategy(schema=OmsAnswer),
        middleware=[ToolCallLimitMiddleware(run_limit=MAX_TOOL_CALLS, exit_behavior="end")],
        context_schema=AgentContext,
        checkpointer=False,  # each question starts fresh
        name="agent",
    )
