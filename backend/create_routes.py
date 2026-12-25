
from pathlib import Path

ROUTE_DIR = Path("app/routes")
ROUTE_DIR.mkdir(parents=True, exist_ok=True)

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

created = 0
skipped = 0

for name in routes:
    file_path = ROUTE_DIR / f"{name}.py"

    if file_path.exists():
        print(f"SKIPPED: {file_path.name}")
        skipped += 1
        continue

    content = '''from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def route_health():
    return {"status": "success"}
'''

    file_path.write_text(content, encoding="utf-8")
    print(f"CREATED: {file_path.name}")
    created += 1

init_file = ROUTE_DIR / "__init__.py"

if not init_file.exists():
    init_file.write_text("", encoding="utf-8")

print("\nRoute structure generation completed!")
print(f"Created: {created}")
print(f"Skipped: {skipped}")
print(f"Total route modules: {len(routes)}")
