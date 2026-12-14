"""The bot's graph: input check, the agent, output check, each node next to the edge that picks what runs after it.
Each node returns only the fields it changes. Print it: python -m bot.graph"""

from collections.abc import Sequence

from langchain.agents.structured_output import StructuredOutputValidationError
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.runtime import Runtime

from bot import guards
from bot.config import MAX_TOOL_CALLS
from bot.llm import OmsAnswer
from bot.state import Deps, State, ToolCall
from bot.tools import AgentContext

CANNOT_ANSWER = "I couldn't produce a reliable answer to that. Please rephrase the question or ask a data analyst."


def build_graph() -> CompiledStateGraph:
    graph = StateGraph(state_schema=State, context_schema=Deps)
    graph.add_node(node="check_question", action=check_question)
    graph.add_node(node="agent", action=run_agent)
    graph.add_node(node="check_answer", action=check_answer)

    graph.add_edge(start_key=START, end_key="check_question")
    graph.add_conditional_edges(source="check_question", path=after_check_question, path_map=["agent", END])
    graph.add_edge(start_key="agent", end_key="check_answer")
    graph.add_edge(start_key="check_answer", end_key=END)
    return graph.compile()


def check_question(state: State) -> dict:
    """Input check. A blocked question ends the graph before any model call."""
    blocked = guards.check_question(question=state["question"])
    return {"blocked": blocked, "reply": blocked or ""}


def after_check_question(state: State) -> str:
    if state["blocked"]:
        return END
    return "agent"


def run_agent(state: State, runtime: Runtime[Deps]) -> dict:
    deps = runtime.context
    messages = [HumanMessage(content=state["question"])]
    try:
        result = deps.agent.invoke(
            input={"messages": messages},
            context=AgentContext(sterling=deps.sterling),
        )
    except StructuredOutputValidationError:
        # The final reply wasn't a valid answer form, for example because it was cut off at the output limit
        return {"answer": None, "tool_calls": (), "hit_limit": False}
    calls = read_calls(messages=result["messages"][len(messages) :])
    return {
        "answer": result.get("structured_response"),
        "tool_calls": calls,
        "hit_limit": len(calls) > MAX_TOOL_CALLS,
    }


def read_calls(messages: Sequence[BaseMessage]) -> tuple[ToolCall, ...]:
    """Each data tool call the agent asked for, in order, paired with its result."""
    results = {}
    for message in messages:
        if isinstance(message, ToolMessage):
            results[message.tool_call_id] = str(message.content)
    calls = []
    for message in messages:
        if isinstance(message, AIMessage):
            for call in message.tool_calls:
                if call["name"] == OmsAnswer.__name__:
                    continue  # the final answer, not a data tool
                calls.append(ToolCall(name=call["name"], args=call["args"], result=results.get(call["id"], "")))
    return tuple(calls)


def check_answer(state: State) -> dict:
    """Output check. Any problem means the user sees the fallback instead of the answer."""
    if state["hit_limit"]:
        return {"problems": ("The agent used more than the allowed number of tool calls.",), "reply": CANNOT_ANSWER}
    answer = state["answer"]
    if answer is None:
        return {"problems": ("The agent gave no valid answer.",), "reply": CANNOT_ANSWER}
    used_data = False
    for call in state["tool_calls"]:
        if not call.result.startswith("Error:"):
            used_data = True
    problems = guards.check_answer(answer=answer, used_data=used_data)
    if problems:
        return {"problems": problems, "reply": CANNOT_ANSWER}
    return {"problems": (), "reply": answer.answer}


if __name__ == "__main__":
    print(build_graph().get_graph().draw_mermaid())
