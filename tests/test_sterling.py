import pytest

from bot.sterling import QueryFailed
from tests.fakes import make_fake_sterling


def test_returns_columns_and_rows(tmp_path):
    sterling = make_fake_sterling(folder=tmp_path)
    result = sterling.run_query(sql="SELECT status, COUNT(*) FROM ORDERS GROUP BY status ORDER BY status", max_rows=10)
    assert result.columns == ("status", "COUNT(*)")
    assert ("Shipped", 2) in result.rows
    assert not result.truncated


def test_stops_at_max_rows(tmp_path):
    sterling = make_fake_sterling(folder=tmp_path)
    result = sterling.run_query(sql="SELECT order_no FROM ORDERS", max_rows=2)
    assert len(result.rows) == 2
    assert result.truncated


def test_the_connection_cannot_write(tmp_path):
    sterling = make_fake_sterling(folder=tmp_path)
    with pytest.raises(QueryFailed):
        sterling.run_query(sql="DELETE FROM ORDERS", max_rows=10)
    assert sterling.run_query(sql="SELECT COUNT(*) FROM ORDERS", max_rows=10).rows == ((5,),)


def test_a_bad_query_raises_query_failed(tmp_path):
    sterling = make_fake_sterling(folder=tmp_path)
    with pytest.raises(QueryFailed):
        sterling.run_query(sql="SELECT nope FROM ORDERS", max_rows=10)
