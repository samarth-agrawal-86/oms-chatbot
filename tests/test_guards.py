import pytest

from bot import guards
from bot.config import MAX_QUESTION_CHARS
from tests.fakes import answer, decline


def test_blank_question_is_blocked():
    assert guards.check_question(question="   ") == "Please type a question."


def test_long_question_is_blocked():
    assert "too long" in guards.check_question(question="x" * (MAX_QUESTION_CHARS + 1))


def test_normal_question_passes():
    assert guards.check_question(question="How many orders shipped yesterday?") is None


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT COUNT(*) FROM ORDERS",
        "select status, count(*) from orders group by status;",
        "WITH shipped AS (SELECT * FROM ORDERS WHERE status = 'Shipped') SELECT COUNT(*) FROM shipped",
    ],
)
def test_read_only_queries_pass(sql):
    assert guards.check_sql(sql=sql) is None


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "12345",
        "DELETE FROM ORDERS",
        "SELECT 1; DROP TABLE ORDERS",
        "WITH x AS (SELECT 1) DELETE FROM ORDERS",
        "SELECT * FROM ORDERS WHERE 1=1 UNION SELECT * FROM x; UPDATE ORDERS SET status = 'x'",
        "PRAGMA table_info(ORDERS)",
    ],
)
def test_other_queries_are_refused(sql):
    assert guards.check_sql(sql=sql) is not None


def test_an_answer_needs_query_data():
    assert guards.check_answer(answer=answer(), used_data=False) != ()
    assert guards.check_answer(answer=answer(), used_data=True) == ()


def test_a_decline_needs_no_data():
    assert guards.check_answer(answer=decline(), used_data=False) == ()
