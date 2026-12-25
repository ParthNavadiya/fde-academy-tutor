import sqlite3
import pytest


@pytest.fixture
def db(tmp_path):
    conn = sqlite3.connect(tmp_path / "orders.sqlite3")
    try:
        conn.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, total INTEGER)")
        conn.commit()
        yield conn
    finally:
        conn.close()


def test_write_order(db):
    with db:
        db.execute("INSERT INTO orders VALUES (?, ?)", (101, 7500))
    assert db.execute("SELECT total FROM orders WHERE id=101").fetchone() == (7500,)


def test_independent_database(db):
    assert db.execute("SELECT COUNT(*) FROM orders").fetchone() == (0,)


def test_duplicate_rejected(db):
    with db:
        db.execute("INSERT INTO orders VALUES (?, ?)", (101, 7500))
    with pytest.raises(sqlite3.IntegrityError):
        with db:
            db.execute("INSERT INTO orders VALUES (?, ?)", (101, 9999))
    assert db.execute("SELECT total FROM orders").fetchone() == (7500,)
