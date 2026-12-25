
from pathlib import Path

files = [
    "app/models/user.py",
    "app/schemas/user.py",
    "app/services/user_service.py",
    "app/utils/security.py",
    "app/config.py",
    "app/routes/auth.py",
]

for filename in files:
    path = Path(filename)

    print("\n" + "=" * 70)
    print(f"FILE: {filename}")
    print("=" * 70)

    if path.exists():
        print(path.read_text(encoding="utf-8"))
    else:
        print("FILE NOT FOUND")
