import sqlite3
from pathlib import Path


class Database:
    """Small SQLite helper used by the cruise management system."""

    def __init__(self, db_path="data/cruise.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.create_tables()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_tables(self):
        with self.connect() as con:
            con.executescript("""
                CREATE TABLE IF NOT EXISTS cabins (
                    cabin_no INTEGER PRIMARY KEY,
                    cabin_type TEXT NOT NULL,
                    price_per_night REAL NOT NULL,
                    ocean_view INTEGER NOT NULL DEFAULT 1,
                    max_guests INTEGER NOT NULL DEFAULT 2,
                    facilities TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS bookings (
                    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    guest_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    passport_no TEXT NOT NULL,
                    cabin_no INTEGER NOT NULL,
                    check_in TEXT NOT NULL,
                    check_out TEXT NOT NULL,
                    adults INTEGER NOT NULL,
                    children INTEGER NOT NULL DEFAULT 0,
                    special_requests TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Pending',
                    total_price REAL NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (cabin_no) REFERENCES cabins(cabin_no)
                );

                CREATE TABLE IF NOT EXISTS expenses (
                    expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    expense_date TEXT NOT NULL,
                    notes TEXT DEFAULT ''
                );
            """)

    def fetch_all(self, query, params=()):
        with self.connect() as con:
            return con.execute(query, params).fetchall()

    def fetch_one(self, query, params=()):
        with self.connect() as con:
            return con.execute(query, params).fetchone()

    def execute(self, query, params=()):
        with self.connect() as con:
            cursor = con.execute(query, params)
            return cursor.lastrowid
