from collections import Counter
import contextlib
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest


# The playground saves this real pytest module in a disposable directory.
TEST_SOURCE = '''
import sqlite3
import pytest


@pytest.fixture
def db(tmp_path):
    conn = sqlite3.connect(tmp_path / "invoices.sqlite3")
    try:
        conn.execute("CREATE TABLE invoices(id TEXT PRIMARY KEY, cents INTEGER)")
        conn.commit()
        yield conn
    finally:
        conn.close()


def review_route(cents):
    if type(cents) is not int or cents < 0:
        raise ValueError("non-negative integer cents required")
    return "finance" if cents >= 5000 else "standard"


@pytest.mark.parametrize("cents,expected", [
    (0, "standard"), (4999, "standard"),
    (5000, "finance"), (5001, "finance")
])
def test_review_boundary(cents, expected):
    assert review_route(cents) == expected


@pytest.mark.parametrize("bad", [-1, True, "5000"])
def test_invalid_amount(bad):
    with pytest.raises(ValueError, match="non-negative integer cents"):
        review_route(bad)


def test_write(db):
    with db:
        db.execute("INSERT INTO invoices VALUES (?, ?)", ("INV-1", 5000))
    assert db.execute("SELECT COUNT(*) FROM invoices").fetchone() == (1,)


def test_isolated(db):
    assert db.execute("SELECT COUNT(*) FROM invoices").fetchone() == (0,)
'''


class ResultCounter:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.by_name = Counter()

    def pytest_runtest_logreport(self, report):
        if report.when == "call" and report.passed:
            self.passed += 1
            name = report.nodeid.split('::')[-1].split('[')[0]
            self.by_name[name] += 1
        if report.failed:
            self.failed += 1


def main():
    with TemporaryDirectory() as folder:
        file = Path(folder) / "test_fixture_cases.py"
        file.write_text(TEST_SOURCE, encoding="utf-8")
        counter = ResultCounter()
        captured = io.StringIO()
        # Disable unrelated installed plugins for the reproducible local lab.
        with patch.dict(os.environ, {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}):
            with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
                code = pytest.main(
                    [str(file), "-q", "-p", "no:cacheprovider"],
                    plugins=[counter],
                )
        if code != pytest.ExitCode.OK:
            print(captured.getvalue())
            raise SystemExit(int(code))
        print("pytest cases passed:", counter.passed)
        print("pytest failures:", counter.failed)
        print(f"Boundary cases: {counter.by_name['test_review_boundary']} | "
              f"invalid cases: {counter.by_name['test_invalid_amount']} | "
              f"database cases: {counter.by_name['test_write'] + counter.by_name['test_isolated']}")


if __name__ == "__main__":
    main()
