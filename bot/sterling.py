"""The only code that talks to Sterling. Today it reads a local read-only SQLite file shaped like Sterling's tables;
the body of run_query changes when the real access path is known (see docs/architecture.md, Decisions pending)."""

import sqlite3
from dataclasses import dataclass


class QueryFailed(ValueError):
    """The database rejected the query. The message says why, without any row data."""


@dataclass(frozen=True)
class QueryResult:
    columns: tuple[str, ...]
    rows: tuple[tuple, ...]
    truncated: bool  # more rows matched than max_rows


class Sterling:
    def __init__(self, database: str) -> None:
        self._uri = f"file:{database}?mode=ro"  # the connection cannot write

    def run_query(self, sql: str, max_rows: int) -> QueryResult:
        connection = sqlite3.connect(self._uri, uri=True)
        try:
            cursor = connection.execute(sql)
            columns = tuple(column[0] for column in cursor.description)
            fetched = cursor.fetchmany(max_rows + 1)
        except sqlite3.Error as error:
            raise QueryFailed(str(error)) from error
        finally:
            connection.close()
        return QueryResult(columns=columns, rows=tuple(fetched[:max_rows]), truncated=len(fetched) > max_rows)
