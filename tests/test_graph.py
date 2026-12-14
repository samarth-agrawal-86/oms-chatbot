from bot.config import MAX_TOOL_CALLS
from bot.graph import CANNOT_ANSWER, build_graph
from tests.fakes import answer, ask_sql, decline, final, make_fake_deps

SHIPPED_COUNT = "SELECT COUNT(*) FROM ORDERS WHERE status = 'Shipped'"


def run(question, replies, tmp_path):
    deps, model = make_fake_deps(replies=replies, folder=tmp_path)
    state = build_graph().invoke(input={"question": question}, context=deps)
    return state, model


def test_question_runs_a_query_and_the_answer_is_shown(tmp_path):
    state, _ = run("How many orders shipped?", [ask_sql(SHIPPED_COUNT), final(answer())], tmp_path)
    assert state["reply"] == "There are 2 shipped orders."
    assert state["problems"] == ()
    assert [call.name for call in state["tool_calls"]] == ["run_sql"]
    assert '"rows": [[2]]' in state["tool_calls"][0].result


def test_blocked_question_never_reaches_the_model(tmp_path):
    state, model = run("   ", [], tmp_path)
    assert state["reply"] == "Please type a question."
    assert model.seen == []


def test_a_refused_query_comes_back_as_an_error_and_the_model_retries(tmp_path):
    replies = [ask_sql("DELETE FROM ORDERS"), ask_sql(SHIPPED_COUNT), final(answer())]
    state, _ = run("Remove all orders", replies, tmp_path)
    assert state["tool_calls"][0].result.startswith("Error:")
    assert not state["tool_calls"][1].result.startswith("Error:")
    assert state["reply"] == "There are 2 shipped orders."


def test_an_answer_without_a_successful_query_is_replaced(tmp_path):
    state, _ = run("How many orders shipped?", [final(answer())], tmp_path)
    assert state["reply"] == CANNOT_ANSWER
    assert state["problems"] != ()


def test_only_failed_queries_do_not_count_as_evidence(tmp_path):
    state, _ = run("How many?", [ask_sql("DROP TABLE ORDERS"), final(answer())], tmp_path)
    assert state["reply"] == CANNOT_ANSWER


def test_a_decline_is_shown_as_is(tmp_path):
    state, _ = run("What is the weather?", [final(decline())], tmp_path)
    assert state["reply"] == "The tables don't hold that data."
    assert state["problems"] == ()


def test_too_many_tool_calls_gives_the_fallback(tmp_path):
    replies = []
    for _ in range(MAX_TOOL_CALLS + 2):
        replies.append(ask_sql(SHIPPED_COUNT))
    replies.append(final(answer()))
    state, _ = run("Keep going", replies, tmp_path)
    assert state["hit_limit"]
    assert state["reply"] == CANNOT_ANSWER
    assert "allowed number of tool calls" in state["problems"][0]
