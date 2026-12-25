import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
from .domain import Invoice, Review


class Conflict(ValueError):
    """Same tenant and invoice ID used for different invoice content."""


def fingerprint(invoice: Invoice) -> str:
    return hashlib.sha256(invoice.model_dump_json().encode("utf-8")).hexdigest()


class ReviewStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn, conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS reviews (
                tenant TEXT NOT NULL, invoice_id TEXT NOT NULL,
                digest TEXT NOT NULL, result TEXT NOT NULL,
                PRIMARY KEY(tenant, invoice_id)
            )""")

    def _connect(self):
        return sqlite3.connect(self.path, timeout=2)

    def _read(self, conn, tenant, invoice_id, digest=None):
        row = conn.execute(
            "SELECT digest,result FROM reviews WHERE tenant=? AND invoice_id=?",
            (tenant, invoice_id)
        ).fetchone()
        if row is None:
            return None
        if digest is not None and row[0] != digest:
            raise Conflict("invoice ID already used with different content")
        return Review.model_validate_json(row[1])

    def get(self, tenant, invoice_id, digest=None):
        with closing(self._connect()) as conn:
            return self._read(conn, tenant, invoice_id, digest)

    def save(self, invoice: Invoice, result: Review) -> Review:
        if (result.tenant, result.invoice_id) != (invoice.tenant, invoice.invoice_id):
            raise ValueError("result identity mismatch")
        digest = fingerprint(invoice)
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO reviews VALUES(?,?,?,?) ON CONFLICT(tenant,invoice_id) DO NOTHING",
                (invoice.tenant, invoice.invoice_id, digest, result.model_dump_json())
            )
            stored = self._read(conn, invoice.tenant, invoice.invoice_id, digest)
            if stored is None:
                raise RuntimeError("review not stored")
            return stored

    def count(self):
        with closing(self._connect()) as conn:
            return conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
