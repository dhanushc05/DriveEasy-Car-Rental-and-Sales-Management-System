
from pathlib import Path

# 1. Add the admin update schema
schema_file = Path("app/schemas/user.py")
schema_content = schema_file.read_text(encoding="utf-8")

if "class UserAdminUpdate" not in schema_content:
    schema_content += '''

from typing import Literal


class UserAdminUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    role: Literal["admin", "staff", "customer"] | None = None
    is_active: bool | None = None
'''
    schema_file.write_text(schema_content, encoding="utf-8")
    print("UPDATED: app/schemas/user.py")
else:
    print("SKIPPED: UserAdminUpdate already exists")


# 2. Create the user management routes
users_route = '''
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User
from app.schemas.user import UserResponse, UserAdminUpdate

router = APIRouter()


@router.get("/", response_model=list[UserResponse])
def list_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    return (
        db.query(User)
        .order_by(User.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    update_data: UserAdminUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    changes = update_data.model_dump(exclude_unset=True, exclude_none=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one valid field to update"
        )

    if user.id == admin.id:
        if changes.get("role") not in (None, "admin"):
            raise HTTPException(
                status_code=400,
                detail="You cannot remove your own admin role"
            )

        if changes.get("is_active") is False:
            raise HTTPException(
                status_code=400,
                detail="You cannot deactivate your own account"
            )

    for field, value in changes.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
'''

Path("app/routes/users.py").write_text(
    users_route.strip() + "\n",
    encoding="utf-8"
)
print("CREATED: app/routes/users.py")


# 3. Create a secure initial admin account script
admin_script = '''
from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


def create_admin():
    print("\\\\nDriveEasy - Initial Admin Account Setup")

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

        print("\\\\nAdmin account created successfully!")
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
'''

Path("create_admin.py").write_text(
    admin_script.strip() + "\n",
    encoding="utf-8"
)
print("CREATED: create_admin.py")

print("\\nUser Management module generated successfully!")
