
from pathlib import Path

utils_dir = Path("app/utils")
utils_dir.mkdir(parents=True, exist_ok=True)

file_path = utils_dir / "security.py"

content = '''from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)
'''

if file_path.exists():
    print("security.py already exists. No changes made.")
else:
    file_path.write_text(content, encoding="utf-8")
    print("security.py created successfully!")
