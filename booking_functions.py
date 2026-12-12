
from datetime import datetime
from database import (
    get_equipment,
    get_reservations,
    check_availability,
    create_reservation,
    cancel_reservation,
    db_connection
)
from psycopg2.extras import RealDictCursor


def parse_datetime(value):
    """Convert ISO datetime strings into Python datetime objects."""

    if isinstance(value, datetime):
        return value

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise ValueError(
            "Invalid date/time. Use ISO format, "
            "for example 2026-12-13T10:00:00+05:30"
        )


def find_equipment(equipment_name):
    """Find equipment using its name."""

    equipment = get_equipment()

    matches = [
        item for item in equipment
        if item["name"].lower() == equipment_name.strip().lower()
    ]

    if not matches:
        matches = [
            item for item in equipment
            if equipment_name.strip().lower() in item["name"].lower()
        ]

    if not matches:
        raise ValueError(
            f"Equipment '{equipment_name}' was not found."
        )

    if len(matches) > 1:
        raise ValueError(
            "Multiple equipment items matched. Please provide the full name."
        )

    return matches[0]


def list_equipment():
    """Display all available equipment."""

    equipment = get_equipment()

    return [
        {
            "equipment_id": item["equipment_id"],
            "name": item["name"],
            "category": item["category"],
            "description": item["description"]
        }
        for item in equipment
    ]


def check_equipment_availability(
    equipment_name,
    start_time,
    end_time
):
    """Check equipment availability."""

    item = find_equipment(equipment_name)

    start = parse_datetime(start_time)
    end = parse_datetime(end_time)

    available = check_availability(
        item["equipment_id"],
        start,
        end
    )

    return {
        "equipment": item["name"],
        "available": available,
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
        "message": (
            "Equipment is available."
            if available
            else "Equipment is already reserved for this period."
        )
    }


def book_equipment(
    equipment_name,
    customer_name,
    start_time,
    end_time
):
    """Create a new equipment reservation."""

    item = find_equipment(equipment_name)

    start = parse_datetime(start_time)
    end = parse_datetime(end_time)

    reservation_id = create_reservation(
        equipment_id=item["equipment_id"],
        customer_name=customer_name,
        start_time=start,
        end_time=end
    )

    return {
        "success": True,
        "reservation_id": reservation_id,
        "equipment": item["name"],
        "customer_name": customer_name,
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
        "message": "Reservation created successfully."
    }


def view_reservations():
    """Retrieve all reservation records."""

    reservations = get_reservations()

    return [
        {
            "reservation_id": item["reservation_id"],
            "customer_name": item["customer_name"],
            "equipment": item["equipment_name"],
            "category": item["equipment_category"],
            "start_time": item["start_time"].isoformat(),
            "end_time": item["end_time"].isoformat(),
            "status": item["status"]
        }
        for item in reservations
    ]


def cancel_booking(reservation_id):
    """Cancel an existing reservation."""

    success = cancel_reservation(int(reservation_id))

    if not success:
        return {
            "success": False,
            "message": (
                "Reservation not found or already cancelled."
            )
        }

    return {
        "success": True,
        "reservation_id": int(reservation_id),
        "message": "Reservation cancelled successfully."
    }


def modify_booking(
    reservation_id,
    new_start_time,
    new_end_time
):
    """Modify an existing reservation safely."""

    reservation_id = int(reservation_id)

    start = parse_datetime(new_start_time)
    end = parse_datetime(new_end_time)

    if start >= end:
        raise ValueError("End time must be after start time.")

    with db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            cur.execute("""
                SELECT equipment_id
                FROM reservations
                WHERE reservation_id = %s
                AND status = 'confirmed'
                FOR UPDATE;
            """, (reservation_id,))

            reservation = cur.fetchone()

            if not reservation:
                return {
                    "success": False,
                    "message": "Active reservation not found."
                }

            equipment_id = reservation["equipment_id"]

            cur.execute(
                "SELECT pg_advisory_xact_lock(%s);",
                (equipment_id,)
            )

            cur.execute("""
                SELECT reservation_id
                FROM reservations
                WHERE equipment_id = %s
                AND status = 'confirmed'
                AND reservation_id != %s
                AND start_time < %s
                AND end_time > %s
                LIMIT 1;
            """, (
                equipment_id,
                reservation_id,
                end,
                start
            ))

            if cur.fetchone():
                raise ValueError(
                    "Cannot modify booking. "
                    "Equipment is already reserved during this period."
                )

            cur.execute("""
                UPDATE reservations
                SET start_time = %s,
                    end_time = %s
                WHERE reservation_id = %s
                AND status = 'confirmed';
            """, (start, end, reservation_id))

    return {
        "success": True,
        "reservation_id": reservation_id,
        "new_start_time": start.isoformat(),
        "new_end_time": end.isoformat(),
        "message": "Reservation modified successfully."
    }
