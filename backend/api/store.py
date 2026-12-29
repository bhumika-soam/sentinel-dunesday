"""SQLite log of records and operator actions."""
import sqlite3
from dataclasses import astuple


class Store:
    def __init__(self, path: str = "sentinel.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS records (
                run INTEGER, owner TEXT, peer TEXT, direction TEXT,
                msg_id TEXT, tick INTEGER, type TEXT, size INTEGER);
            CREATE TABLE IF NOT EXISTS approvals (run INTEGER, tick INTEGER, action TEXT, node TEXT);
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY, scenario TEXT, target TEXT, seed INTEGER);
        """)

    def new_run(self, scenario, target, seed) -> int:
        with self.db:
            return self.db.execute("INSERT INTO runs (scenario, target, seed) VALUES (?,?,?)",
                                   (scenario, target, seed)).lastrowid

    def add_records(self, run, records):
        with self.db:
            self.db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?)",
                                [(run, *astuple(r)) for r in records])

    def add_approval(self, run, tick, action, node):
        with self.db:
            self.db.execute("INSERT INTO approvals VALUES (?,?,?,?)", (run, tick, action, node))
