
from pathlib import Path

files = [
    "app/models/customer.py",
    "app/schemas/customer.py",
    "app/repositories/customer_repository.py",
    "app/routes/customers.py",
]

for filename in files:
    path = Path(filename)

    print("\n" + "=" * 65)
    print(f"FILE: {filename}")
    print("=" * 65)

    if path.exists():
        print(path.read_text(encoding="utf-8"))
    else:
        print("FILE NOT FOUND")
