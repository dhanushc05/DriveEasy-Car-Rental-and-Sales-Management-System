
from pathlib import Path

main_file = Path("app/main.py")

routes = [
    "auth",
    "users",
    "branches",
    "customers",
    "staff",
    "cars",
    "bookings",
    "rentals",
    "inspections",
    "damages",
    "maintenance",
    "sales",
    "payments",
    "invoices",
    "coupons",
    "reviews",
    "pricing",
    "notifications",
    "comparisons",
    "recommendations",
    "dashboard",
    "reports",
]

if not main_file.exists():
    raise FileNotFoundError("app/main.py not found")

content = main_file.read_text(encoding="utf-8")

if "# DRIVE EASY ROUTES" in content:
    print("Routes are already registered. No changes made.")
else:
    registration = "\n\n# DRIVE EASY ROUTES\n"

    for route in routes:
        registration += (
            f"from app.routes.{route} import router as {route}_router\n"
        )

    registration += "\n"

    for route in routes:
        registration += (
            f'app.include_router({route}_router, prefix="/{route}", '
            f'tags=["{route.title()}"])\n'
        )

    main_file.write_text(
        content + registration,
        encoding="utf-8"
    )

    print("All 22 routes registered successfully!")
