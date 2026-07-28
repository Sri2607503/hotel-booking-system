"""
queries.py
----------
Reusable data-access helpers shared by every page.

All functions work against either MySQL or SQLite by using the connection
and placeholder helpers defined in database.py, and they always return plain
Python structures (lists of dicts) so the UI layer stays database-agnostic.
"""

from contextlib import contextmanager

import pandas as pd

from database import get_connection, _use_mysql, _placeholder


# ─────────────────────────────────────────────
# Low level helpers
# ─────────────────────────────────────────────

@contextmanager
def _cursor():
    """Yield a (connection, cursor, placeholder) tuple and clean up afterwards."""
    conn = get_connection()
    use_mysql = _use_mysql()
    cur = conn.cursor()
    try:
        yield conn, cur, _placeholder(use_mysql)
        if not use_mysql:
            conn.commit()
    finally:
        conn.close()


def _rows_to_dicts(cur):
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def run_query(sql: str, params=()):
    """Run a SELECT and return a list of dicts."""
    with _cursor() as (conn, cur, ph):
        cur.execute(sql, params)
        return _rows_to_dicts(cur)


def run_query_df(sql: str, params=()) -> pd.DataFrame:
    """Run a SELECT and return a pandas DataFrame."""
    return pd.DataFrame(run_query(sql, params))


def execute(sql: str, params=()):
    """Run an INSERT/UPDATE/DELETE and return lastrowid."""
    with _cursor() as (conn, cur, ph):
        cur.execute(sql, params)
        return getattr(cur, "lastrowid", None)


def ph() -> str:
    return _placeholder(_use_mysql())


# ─────────────────────────────────────────────
# Guests (People)
# ─────────────────────────────────────────────

def get_guests(search: str = "") -> pd.DataFrame:
    p = ph()
    if search:
        like = f"%{search}%"
        sql = (
            "SELECT * FROM guests "
            f"WHERE full_name LIKE {p} OR email LIKE {p} "
            f"OR phone LIKE {p} OR nationality LIKE {p} "
            "ORDER BY guest_id DESC"
        )
        return run_query_df(sql, (like, like, like, like))
    return run_query_df("SELECT * FROM guests ORDER BY guest_id DESC")


def get_guest(guest_id: int):
    p = ph()
    rows = run_query(f"SELECT * FROM guests WHERE guest_id = {p}", (guest_id,))
    return rows[0] if rows else None


def add_guest(full_name, email, phone, id_number, nationality, address):
    p = ph()
    return execute(
        f"INSERT INTO guests (full_name,email,phone,id_number,nationality,address) "
        f"VALUES ({p},{p},{p},{p},{p},{p})",
        (full_name, email, phone, id_number, nationality, address),
    )


def update_guest(guest_id, full_name, email, phone, id_number, nationality, address):
    p = ph()
    execute(
        f"UPDATE guests SET full_name={p}, email={p}, phone={p}, "
        f"id_number={p}, nationality={p}, address={p} WHERE guest_id={p}",
        (full_name, email, phone, id_number, nationality, address, guest_id),
    )


def delete_guest(guest_id):
    p = ph()
    execute(f"DELETE FROM guests WHERE guest_id = {p}", (guest_id,))


def guest_has_bookings(guest_id) -> bool:
    p = ph()
    rows = run_query(f"SELECT COUNT(*) AS n FROM bookings WHERE guest_id = {p}", (guest_id,))
    return bool(rows and rows[0]["n"] > 0)


def email_exists(email, exclude_id=None) -> bool:
    p = ph()
    if exclude_id is None:
        rows = run_query(f"SELECT COUNT(*) AS n FROM guests WHERE email = {p}", (email,))
    else:
        rows = run_query(
            f"SELECT COUNT(*) AS n FROM guests WHERE email = {p} AND guest_id <> {p}",
            (email, exclude_id),
        )
    return bool(rows and rows[0]["n"] > 0)


# ─────────────────────────────────────────────
# Rooms
# ─────────────────────────────────────────────

def get_rooms(status: str = "All") -> pd.DataFrame:
    if status and status != "All":
        p = ph()
        return run_query_df(
            f"SELECT * FROM rooms WHERE status = {p} ORDER BY room_number", (status,)
        )
    return run_query_df("SELECT * FROM rooms ORDER BY room_number")


def get_available_rooms() -> pd.DataFrame:
    return run_query_df(
        "SELECT * FROM rooms WHERE status = 'available' ORDER BY room_number"
    )


def add_room(room_number, room_type, floor, capacity, price, status, description):
    p = ph()
    return execute(
        f"INSERT INTO rooms (room_number,room_type,floor,capacity,price_per_night,status,description) "
        f"VALUES ({p},{p},{p},{p},{p},{p},{p})",
        (room_number, room_type, floor, capacity, price, status, description),
    )


def update_room(room_id, room_number, room_type, floor, capacity, price, status, description):
    p = ph()
    execute(
        f"UPDATE rooms SET room_number={p}, room_type={p}, floor={p}, capacity={p}, "
        f"price_per_night={p}, status={p}, description={p} WHERE room_id={p}",
        (room_number, room_type, floor, capacity, price, status, description, room_id),
    )


def set_room_status(room_id, status):
    p = ph()
    execute(f"UPDATE rooms SET status={p} WHERE room_id={p}", (status, room_id))


def delete_room(room_id):
    p = ph()
    execute(f"DELETE FROM rooms WHERE room_id = {p}", (room_id,))


def room_number_exists(room_number, exclude_id=None) -> bool:
    p = ph()
    if exclude_id is None:
        rows = run_query(f"SELECT COUNT(*) AS n FROM rooms WHERE room_number = {p}", (room_number,))
    else:
        rows = run_query(
            f"SELECT COUNT(*) AS n FROM rooms WHERE room_number = {p} AND room_id <> {p}",
            (room_number, exclude_id),
        )
    return bool(rows and rows[0]["n"] > 0)


# ─────────────────────────────────────────────
# Bookings
# ─────────────────────────────────────────────

def get_bookings(status: str = "All") -> pd.DataFrame:
    base = (
        "SELECT b.booking_id, g.full_name AS guest, r.room_number, r.room_type, "
        "b.check_in, b.check_out, b.adults, b.children, b.total_amount, "
        "b.status, b.payment_status, b.special_requests, b.guest_id, b.room_id "
        "FROM bookings b "
        "JOIN guests g ON b.guest_id = g.guest_id "
        "JOIN rooms  r ON b.room_id  = r.room_id "
    )
    if status and status != "All":
        p = ph()
        return run_query_df(base + f"WHERE b.status = {p} ORDER BY b.booking_id DESC", (status,))
    return run_query_df(base + "ORDER BY b.booking_id DESC")


def add_booking(guest_id, room_id, check_in, check_out, adults, children,
                total_amount, status, payment_status, special_requests):
    p = ph()
    booking_id = execute(
        f"INSERT INTO bookings (guest_id,room_id,check_in,check_out,adults,children,"
        f"total_amount,status,payment_status,special_requests) "
        f"VALUES ({p},{p},{p},{p},{p},{p},{p},{p},{p},{p})",
        (guest_id, room_id, check_in, check_out, adults, children,
         total_amount, status, payment_status, special_requests),
    )
    if status in ("confirmed", "checked_in"):
        set_room_status(room_id, "occupied")
    return booking_id


def update_booking_status(booking_id, status, room_id):
    p = ph()
    execute(f"UPDATE bookings SET status={p} WHERE booking_id={p}", (status, booking_id))
    if status == "checked_in":
        set_room_status(room_id, "occupied")
    elif status in ("checked_out", "cancelled"):
        set_room_status(room_id, "available")


def update_payment_status(booking_id, payment_status):
    p = ph()
    execute(f"UPDATE bookings SET payment_status={p} WHERE booking_id={p}",
            (payment_status, booking_id))


def delete_booking(booking_id, room_id):
    p = ph()
    execute(f"DELETE FROM bookings WHERE booking_id = {p}", (booking_id,))
    set_room_status(room_id, "available")


# ─────────────────────────────────────────────
# Dashboard / Report aggregates
# ─────────────────────────────────────────────

def counts():
    def one(sql, params=()):
        rows = run_query(sql, params)
        return rows[0]["n"] if rows else 0

    return {
        "rooms": one("SELECT COUNT(*) AS n FROM rooms"),
        "available_rooms": one("SELECT COUNT(*) AS n FROM rooms WHERE status='available'"),
        "occupied_rooms": one("SELECT COUNT(*) AS n FROM rooms WHERE status='occupied'"),
        "guests": one("SELECT COUNT(*) AS n FROM guests"),
        "bookings": one("SELECT COUNT(*) AS n FROM bookings"),
        "active_bookings": one(
            "SELECT COUNT(*) AS n FROM bookings WHERE status IN ('confirmed','checked_in')"
        ),
    }


def total_revenue() -> float:
    rows = run_query(
        "SELECT COALESCE(SUM(total_amount),0) AS n FROM bookings WHERE payment_status='paid'"
    )
    return float(rows[0]["n"]) if rows else 0.0


def revenue_by_room_type() -> pd.DataFrame:
    return run_query_df(
        "SELECT r.room_type, COALESCE(SUM(b.total_amount),0) AS revenue, "
        "COUNT(b.booking_id) AS bookings "
        "FROM rooms r LEFT JOIN bookings b ON r.room_id = b.room_id "
        "GROUP BY r.room_type ORDER BY revenue DESC"
    )


def bookings_by_status() -> pd.DataFrame:
    return run_query_df(
        "SELECT status, COUNT(*) AS count FROM bookings GROUP BY status"
    )


def rooms_by_status() -> pd.DataFrame:
    return run_query_df(
        "SELECT status, COUNT(*) AS count FROM rooms GROUP BY status"
    )
