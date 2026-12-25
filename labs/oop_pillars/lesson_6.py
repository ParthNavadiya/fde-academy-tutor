import sqlite3
from typing import Protocol


MAX_TICKET_ID = 2**63 - 1


class Repository(Protocol):
    def save(self, ticket_id: int, title: str) -> None: ...
    def get(self, ticket_id: int) -> str | None: ...


class MemoryRepository:
    def __init__(self):
        self._rows: dict[int, str] = {}

    def save(self, ticket_id: int, title: str) -> None:
        self._rows[ticket_id] = title

    def get(self, ticket_id: int) -> str | None:
        return self._rows.get(ticket_id)


class SQLiteRepository:
    def __init__(self, connection: sqlite3.Connection):
        self._connection = connection
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS tickets "
                "(id INTEGER PRIMARY KEY, title TEXT NOT NULL)"
            )

    def save(self, ticket_id: int, title: str) -> None:
        with self._connection:
            self._connection.execute(
                "INSERT INTO tickets(id,title) VALUES (?,?) "
                "ON CONFLICT(id) DO UPDATE SET title=excluded.title",
                (ticket_id, title),
            )

    def get(self, ticket_id: int) -> str | None:
        row = self._connection.execute(
            "SELECT title FROM tickets WHERE id=?", (ticket_id,)
        ).fetchone()
        return row[0] if row is not None else None


class TicketService:
    def __init__(self, repository: Repository):
        self.repository = repository

    def register(self, ticket_id: int, title: str) -> None:
        if type(ticket_id) is not int or not 1 <= ticket_id <= MAX_TICKET_ID:
            raise ValueError("ID must be a positive signed 64-bit integer")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("nonblank title required")
        self.repository.save(ticket_id, title.strip())

    def lookup(self, ticket_id: int) -> str | None:
        if type(ticket_id) is not int or not 1 <= ticket_id <= MAX_TICKET_ID:
            raise ValueError("ID must be a positive signed 64-bit integer")
        return self.repository.get(ticket_id)


if __name__ == "__main__":
    connection = sqlite3.connect(":memory:")
    try:
        for repo in (MemoryRepository(), SQLiteRepository(connection)):
            service = TicketService(repo)
            service.register(1, " Outage ")
            service.register(1, "Resolved")
            print(type(repo).__name__, service.lookup(1), service.lookup(2))
        print("SQL rows:", connection.execute("SELECT COUNT(*) FROM tickets").fetchone()[0])
    finally:
        connection.close()
