"""
database.py
-----------
Handles all database connectivity and schema initialisation.
MySQL is used when the environment variables (DB_HOST, DB_USER, DB_PASSWORD, DB_NAME)
are set; otherwise falls back to SQLite so the preview works without any setup.
"""

import os
import sqlite3
import streamlit as st


# ─────────────────────────────────────────────
# Connection helpers
# ─────────────────────────────────────────────

def _use_mysql() -> bool:
    return bool(os.getenv("DB_HOST"))


def get_connection():
    """Return a live database connection (MySQL or SQLite)."""
    if _use_mysql():
        import mysql.connector
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "Sri@2607503"),
            database=os.getenv("DB_NAME", "hotel_booking"),
            autocommit=True,
        )
    else:
        conn = sqlite3.connect("hotel_booking.db", check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn


def _placeholder(use_mysql: bool) -> str:
    return "%s" if use_mysql else "?"


# ─────────────────────────────────────────────
# Schema initialisation
# ─────────────────────────────────────────────

SCHEMA_MYSQL = """
CREATE TABLE IF NOT EXISTS rooms (
    room_id       INT AUTO_INCREMENT PRIMARY KEY,
    room_number   VARCHAR(10) NOT NULL UNIQUE,
    room_type     VARCHAR(50) NOT NULL,
    floor         INT NOT NULL DEFAULT 1,
    capacity      INT NOT NULL DEFAULT 2,
    price_per_night DECIMAL(10,2) NOT NULL,
    status        ENUM('available','occupied','maintenance') NOT NULL DEFAULT 'available',
    description   TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS guests (
    guest_id      INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(120) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    phone         VARCHAR(30),
    id_number     VARCHAR(50),
    nationality   VARCHAR(60),
    address       TEXT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bookings (
    booking_id    INT AUTO_INCREMENT PRIMARY KEY,
    guest_id      INT NOT NULL,
    room_id       INT NOT NULL,
    check_in      DATE NOT NULL,
    check_out     DATE NOT NULL,
    adults        INT NOT NULL DEFAULT 1,
    children      INT NOT NULL DEFAULT 0,
    total_amount  DECIMAL(10,2) NOT NULL DEFAULT 0,
    status        ENUM('confirmed','checked_in','checked_out','cancelled') NOT NULL DEFAULT 'confirmed',
    payment_status ENUM('pending','paid','refunded') NOT NULL DEFAULT 'pending',
    special_requests TEXT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (guest_id) REFERENCES guests(guest_id) ON DELETE CASCADE,
    FOREIGN KEY (room_id)  REFERENCES rooms(room_id)  ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

SCHEMA_SQLITE = """
CREATE TABLE IF NOT EXISTS rooms (
    room_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number     TEXT NOT NULL UNIQUE,
    room_type       TEXT NOT NULL,
    floor           INTEGER NOT NULL DEFAULT 1,
    capacity        INTEGER NOT NULL DEFAULT 2,
    price_per_night REAL NOT NULL,
    status          TEXT NOT NULL DEFAULT 'available',
    description     TEXT
);

CREATE TABLE IF NOT EXISTS guests (
    guest_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    phone       TEXT,
    id_number   TEXT,
    nationality TEXT,
    address     TEXT,
    created_at  TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_id         INTEGER NOT NULL,
    room_id          INTEGER NOT NULL,
    check_in         TEXT NOT NULL,
    check_out        TEXT NOT NULL,
    adults           INTEGER NOT NULL DEFAULT 1,
    children         INTEGER NOT NULL DEFAULT 0,
    total_amount     REAL NOT NULL DEFAULT 0,
    status           TEXT NOT NULL DEFAULT 'confirmed',
    payment_status   TEXT NOT NULL DEFAULT 'pending',
    special_requests TEXT,
    created_at       TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (guest_id) REFERENCES guests(guest_id),
    FOREIGN KEY (room_id)  REFERENCES rooms(room_id)
);
"""


def init_db():
    """Create tables if they do not exist and seed demo data."""
    use_mysql = _use_mysql()
    conn = get_connection()
    cur = conn.cursor()

    if use_mysql:
        for stmt in SCHEMA_MYSQL.strip().split(";"):
            stmt = stmt.strip()
            if stmt:
                cur.execute(stmt)
    else:
        for stmt in SCHEMA_SQLITE.strip().split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(stmt)
        conn.commit()

    # Seed demo rooms if table is empty
    ph = _placeholder(use_mysql)
    if use_mysql:
        cur.execute("SELECT COUNT(*) FROM rooms")
        count = cur.fetchone()[0]
    else:
        count = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]

    if count == 0:
        _seed_demo_data(conn, use_mysql)

    conn.close()


def _seed_demo_data(conn, use_mysql):
    ph = _placeholder(use_mysql)
    rooms = [
        ("101", "Standard",   1, 2, 150.00, "available", "City view room with queen bed"),
        ("102", "Standard",   1, 2, 150.00, "available", "City view room with twin beds"),
        ("201", "Deluxe",     2, 2, 250.00, "available", "Spacious deluxe room with king bed"),
        ("202", "Deluxe",     2, 3, 270.00, "available", "Deluxe room with extra sofa bed"),
        ("301", "Suite",      3, 4, 450.00, "available", "Junior suite with separate living area"),
        ("302", "Suite",      3, 4, 450.00, "available", "Junior suite with balcony"),
        ("401", "Penthouse",  4, 6, 800.00, "available", "Luxury penthouse with panoramic views"),
        ("103", "Standard",   1, 2, 150.00, "maintenance", "Under renovation"),
    ]
    sql = (
        f"INSERT INTO rooms (room_number,room_type,floor,capacity,price_per_night,status,description) "
        f"VALUES ({ph},{ph},{ph},{ph},{ph},{ph},{ph})"
    )
    if use_mysql:
        cur = conn.cursor()
        cur.executemany(sql, rooms)
    else:
        conn.executemany(sql, rooms)
        conn.commit()

    guests = [
        ("Alice Johnson", "alice@example.com", "+1-555-0101", "P1234567", "American", "123 Main St, New York"),
        ("Bob Smith",     "bob@example.com",   "+44-20-7946", "P7654321", "British",  "45 Baker St, London"),
        ("Cheng Wei",     "cheng@example.com", "+86-138-0000","G8765432", "Chinese",  "88 Nanjing Rd, Shanghai"),
    ]
    sql2 = (
        f"INSERT INTO guests (full_name,email,phone,id_number,nationality,address) "
        f"VALUES ({ph},{ph},{ph},{ph},{ph},{ph})"
    )
    if use_mysql:
        cur.executemany(sql2, guests)
    else:
        conn.executemany(sql2, guests)
        conn.commit()

    bookings = [
        (1, 1, "2025-08-01", "2025-08-05", 1, 0, 600.00,  "confirmed",   "paid",    ""),
        (2, 3, "2025-08-10", "2025-08-12", 2, 1, 540.00,  "confirmed",   "pending", "High floor preferred"),
        (3, 5, "2025-08-15", "2025-08-17", 2, 0, 900.00,  "checked_in",  "paid",    "Late check-in"),
    ]
    sql3 = (
        f"INSERT INTO bookings (guest_id,room_id,check_in,check_out,adults,children,total_amount,status,payment_status,special_requests) "
        f"VALUES ({ph},{ph},{ph},{ph},{ph},{ph},{ph},{ph},{ph},{ph})"
    )
    if use_mysql:
        cur.executemany(sql3, bookings)
    else:
        conn.executemany(sql3, bookings)
        conn.commit()
