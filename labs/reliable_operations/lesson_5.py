import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True)
class Reservation:
    status: str
    owner: str | None = None
    receipt: str | None = None


def request_hash(tenant, key, invoice_id, amount_cents):
    for value in (tenant, key, invoice_id):
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
            raise ValueError("invalid identifier")
    if type(amount_cents) is not int or not 1 <= amount_cents <= 1000000000:
        raise ValueError("invalid integer amount")
    canonical = json.dumps({
        "version": 1, "operation": "invoice_review",
        "invoice_id": invoice_id, "amount_cents": amount_cents,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def initialize(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS reservations (
            tenant TEXT NOT NULL, key TEXT NOT NULL, digest TEXT NOT NULL,
            owner TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('pending','done')),
            receipt TEXT, PRIMARY KEY(tenant, key)
        );
        CREATE TABLE IF NOT EXISTS effects (
            tenant TEXT NOT NULL, key TEXT NOT NULL, invoice_id TEXT NOT NULL,
            amount_cents INTEGER NOT NULL, receipt TEXT NOT NULL,
            PRIMARY KEY(tenant, key)
        );
    """)


def reserve(conn, tenant, key, invoice_id, amount_cents):
    digest = request_hash(tenant, key, invoice_id, amount_cents)
    owner = uuid4().hex
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        inserted = conn.execute(
            "INSERT INTO reservations VALUES (?, ?, ?, ?, 'pending', NULL) "
            "ON CONFLICT(tenant, key) DO NOTHING",
            (tenant, key, digest, owner),
        ).rowcount
        if inserted:
            return Reservation("reserved", owner=owner)
        old_digest, state, receipt = conn.execute(
            "SELECT digest, state, receipt FROM reservations WHERE tenant=? AND key=?",
            (tenant, key),
        ).fetchone()
        if old_digest != digest:
            return Reservation("conflict")
        if state == "done":
            return Reservation("replay", receipt=receipt)
        return Reservation("pending")


def complete(conn, tenant, key, invoice_id, amount_cents, owner):
    digest = request_hash(tenant, key, invoice_id, amount_cents)
    receipt = f"review:{tenant}:{key}"
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        updated = conn.execute(
            "UPDATE reservations SET state='done', receipt=? "
            "WHERE tenant=? AND key=? AND digest=? AND owner=? AND state='pending'",
            (receipt, tenant, key, digest, owner),
        ).rowcount
        if updated != 1:
            raise ValueError("reservation ownership or state mismatch")
        # Simulated local effect in the same SQLite transaction. No external call!
        conn.execute("INSERT INTO effects VALUES (?, ?, ?, ?, ?)",
                     (tenant, key, invoice_id, amount_cents, receipt))
    return receipt


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as conn:
        initialize(conn)
        first = reserve(conn, "a", "op-1", "INV-1", 1000)
        print("first:", first.status)
        print("duplicate:", reserve(conn, "a", "op-1", "INV-1", 1000).status)
        receipt = complete(conn, "a", "op-1", "INV-1", 1000, first.owner)
        print("committed:", receipt)
        replay = reserve(conn, "a", "op-1", "INV-1", 1000)
        print("replay:", replay.status, "| receipt:", replay.receipt)
        print("changed:", reserve(conn, "a", "op-1", "INV-1", 2000).status)
        print("effects:", conn.execute("SELECT COUNT(*) FROM effects").fetchone()[0])
    conn.close()
