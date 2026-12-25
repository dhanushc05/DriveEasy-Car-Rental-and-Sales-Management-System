
from getpass import getpass

from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


def reset_customer_password():
    email = input("Enter customer email: ").strip().lower()

    new_password = getpass("Enter new password: ")
    confirm_password = getpass("Confirm new password: ")

    if len(new_password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if new_password != confirm_password:
        print("Passwords do not match.")
        return

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            print("Customer account not found.")
            return

        if user.role != "customer":
            print("This account is not a customer account.")
            return

        user.hashed_password = hash_password(new_password)
        db.commit()

        print("Customer password reset successfully!")
        print("You can now log in with your new password.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reset_customer_password()
