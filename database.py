
import os
from contextlib import contextmanager

import psycopg2
import streamlit as st
from psycopg2.extras import RealDictCursor


def get_database_url():
    """Read the database URL securely."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        try:
            database_url = st.secrets["DATABASE_URL"]
        except Exception:
            raise RuntimeError(
                "DATABASE_URL not found. "
                "Configure it in .streamlit/secrets.toml"
            )

    return database_url


@contextmanager
def db_connection():
    """Open and safely close a PostgreSQL connection."""

    conn = psycopg2.connect(
        get_database_url(),
        connect_timeout=10
    )

    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    """Create database tables and insert initial equipment."""

    with db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                CREATE TABLE IF NOT EXISTS equipment (
                    equipment_id SERIAL PRIMARY KEY,
                    name VARCHAR(150) NOT NULL UNIQUE,
                    category VARCHAR(100) NOT NULL,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                );
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS reservations (
                    reservation_id SERIAL PRIMARY KEY,
                    equipment_id INTEGER NOT NULL
                        REFERENCES equipment(equipment_id),
                    customer_name VARCHAR(150) NOT NULL,
                    start_time TIMESTAMPTZ NOT NULL,
                    end_time TIMESTAMPTZ NOT NULL,
                    status VARCHAR(20) NOT NULL DEFAULT 'confirmed'
                        CHECK (status IN ('confirmed', 'cancelled')),
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    CHECK (end_time > start_time)
                );
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_reservations_equipment_time
                ON reservations (equipment_id, start_time, end_time);
            """)

            cur.execute("""
                SELECT COUNT(*) FROM equipment;
            """)

            equipment_count = cur.fetchone()[0]

            if equipment_count == 0:

                equipment_data = [
                    (
                        "Dell Latitude Laptop",
                        "Computer",
                        "Business laptop for development and office work"
                    ),
                    (
                        "Canon EOS Camera",
                        "Camera",
                        "Digital camera for photography and video"
                    ),
                    (
                        "Epson Projector",
                        "Presentation",
                        "Projector for meetings and presentations"
                    ),
                    (
                        "Wireless Microphone",
                        "Audio",
                        "Wireless microphone for events"
                    ),
                    (
                        "Apple iPad",
                        "Tablet",
                        "Tablet for presentations and digital work"
                    ),
                    (
                        "Logitech Webcam",
                        "Accessories",
                        "HD webcam for video conferencing"
                    )
                ]

                cur.executemany("""
                    INSERT INTO equipment
                    (name, category, description)
                    VALUES (%s, %s, %s);
                """, equipment_data)

    return True


def get_equipment():
    """Retrieve all equipment from the database."""

    with db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            cur.execute("""
                SELECT *
                FROM equipment
                WHERE is_active = TRUE
                ORDER BY equipment_id;
            """)

            return [dict(row) for row in cur.fetchall()]


def check_availability(equipment_id, start_time, end_time):
    """Check whether equipment is available for a time period."""

    if start_time >= end_time:
        raise ValueError("End time must be after start time.")

    with db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT equipment_id
                FROM equipment
                WHERE equipment_id = %s
                AND is_active = TRUE;
            """, (equipment_id,))

            if not cur.fetchone():
                return False

            cur.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM reservations
                    WHERE equipment_id = %s
                    AND status = 'confirmed'
                    AND start_time < %s
                    AND end_time > %s
                );
            """, (equipment_id, end_time, start_time))

            return not cur.fetchone()[0]


def create_reservation(
    equipment_id,
    customer_name,
    start_time,
    end_time
):
    """Create a reservation with overlap protection."""

    customer_name = customer_name.strip()

    if not customer_name:
        raise ValueError("Customer name is required.")

    if start_time >= end_time:
        raise ValueError("End time must be after start time.")

    with db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            # Serialize booking attempts for this equipment.
            cur.execute(
                "SELECT pg_advisory_xact_lock(%s);",
                (equipment_id,)
            )

            cur.execute("""
                SELECT equipment_id
                FROM equipment
                WHERE equipment_id = %s
                AND is_active = TRUE;
            """, (equipment_id,))

            if not cur.fetchone():
                raise ValueError("Equipment does not exist or is inactive.")

            cur.execute("""
                SELECT reservation_id
                FROM reservations
                WHERE equipment_id = %s
                AND status = 'confirmed'
                AND start_time < %s
                AND end_time > %s
                LIMIT 1;
            """, (equipment_id, end_time, start_time))

            conflict = cur.fetchone()

            if conflict:
                raise ValueError(
                    f"Equipment is already booked. "
                    f"Conflicting reservation: {conflict['reservation_id']}"
                )

            cur.execute("""
                INSERT INTO reservations (
                    equipment_id,
                    customer_name,
                    start_time,
                    end_time
                )
                VALUES (%s, %s, %s, %s)
                RETURNING reservation_id;
            """, (
                equipment_id,
                customer_name,
                start_time,
                end_time
            ))

            result = cur.fetchone()

            return result["reservation_id"]


def get_reservations():
    """Retrieve all reservations with equipment information."""

    with db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            cur.execute("""
                SELECT
                    r.reservation_id,
                    r.customer_name,
                    r.start_time,
                    r.end_time,
                    r.status,
                    e.name AS equipment_name,
                    e.category AS equipment_category
                FROM reservations r
                JOIN equipment e
                    ON r.equipment_id = e.equipment_id
                ORDER BY r.created_at DESC;
            """)

            return [dict(row) for row in cur.fetchall()]


def cancel_reservation(reservation_id):
    """Cancel an existing confirmed reservation."""

    with db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                UPDATE reservations
                SET status = 'cancelled'
                WHERE reservation_id = %s
                AND status = 'confirmed'
                RETURNING reservation_id;
            """, (reservation_id,))

            return cur.fetchone() is not None
