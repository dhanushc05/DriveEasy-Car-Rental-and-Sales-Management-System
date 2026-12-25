from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


def create_admin():
    print("\\nDriveEasy - Initial Admin Account Setup")

    full_name = input("Admin full name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password (minimum 8 characters): ")
    confirm_password = getpass("Confirm password: ")

    if len(full_name) < 2:
        print("Error: Name must contain at least 2 characters.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    db = SessionLocal()

    try:
        existing = db.query(User).filter(User.email == email).first()

        if existing:
            print("Error: This email is already registered.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: admin")

    except IntegrityError:
        db.rollback()
        print("Error: Email already exists.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
