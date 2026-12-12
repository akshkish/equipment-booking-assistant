
from database import init_db, get_equipment

try:
    print("Connecting to Neon PostgreSQL...")

    init_db()

    print("\nDatabase tables created successfully!")

    equipment = get_equipment()

    print("\nEquipment records:")

    for item in equipment:
        print(
            item["equipment_id"],
            "-",
            item["name"],
            "-",
            item["category"]
        )

    print("\nSUCCESS: Database connection is working!")

except Exception as error:
    print("\nDATABASE ERROR:")
    print(error)
