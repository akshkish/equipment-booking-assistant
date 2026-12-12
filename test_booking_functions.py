
from booking_functions import (
    list_equipment,
    view_reservations,
    check_equipment_availability
)

print("\n========== EQUIPMENT INVENTORY ==========")

equipment = list_equipment()

for item in equipment:
    print(
        f'{item["equipment_id"]}. '
        f'{item["name"]} | {item["category"]}'
    )

print("\n========== EXISTING RESERVATIONS ==========")

reservations = view_reservations()

if reservations:
    for booking in reservations:
        print(booking)
else:
    print("No reservations found yet.")

print("\n========== AVAILABILITY TEST ==========")

result = check_equipment_availability(
    "Dell Latitude Laptop",
    "2030-01-15T10:00:00+05:30",
    "2030-01-15T14:00:00+05:30"
)

print(result)

print("\nSUCCESS: Booking functions are working!")
