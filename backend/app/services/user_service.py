from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import hash_password, verify_password


class UserService:

    @staticmethod
    def register(db: Session, full_name: str, email: str, password: str):
        existing_user = db.query(User).filter(User.email == email).first()

        if existing_user:
            raise ValueError("Email already registered")

        user = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password)
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, email: str, password: str):
        user = db.query(User).filter(User.email == email).first()

        if not user or not verify_password(password, user.hashed_password):
            return None

        if not user.is_active:
            return None

        return user
