
from pathlib import Path

# 1. Add a safe customer profile creation schema
schema_path = Path("app/schemas/customer.py")
schema = schema_path.read_text(encoding="utf-8")

if "class CustomerProfileCreate" not in schema:
    schema += '''

class CustomerProfileCreate(BaseModel):
    phone: str | None = Field(default=None, max_length=15)
    driving_license_number: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, max_length=10)
'''
    schema_path.write_text(schema, encoding="utf-8")
    print("UPDATED: app/schemas/customer.py")
else:
    print("SKIPPED: CustomerProfileCreate already exists")


# 2. Implement customer APIs
route_code = '''
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.models.customer import Customer
from app.schemas.customer import (
    CustomerProfileCreate,
    CustomerUpdate,
    CustomerResponse
)

router = APIRouter()


@router.post(
    "/me",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_my_profile(
    profile_data: CustomerProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("customer"))
):
    existing = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Customer profile already exists"
        )

    customer = Customer(
        user_id=current_user.id,
        **profile_data.model_dump()
    )

    try:
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Phone number or driving license already exists"
        )


@router.get("/me", response_model=CustomerResponse)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("customer"))
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found. Create your profile first."
        )

    return customer


@router.patch("/me", response_model=CustomerResponse)
def update_my_profile(
    update_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("customer"))
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    changes = update_data.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    for field, value in changes.items():
        setattr(customer, field, value)

    try:
        db.commit()
        db.refresh(customer)
        return customer

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Phone number or driving license already exists"
        )


@router.get("/", response_model=list[CustomerResponse])
def list_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    return (
        db.query(Customer)
        .order_by(Customer.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer
'''

Path("app/routes/customers.py").write_text(
    route_code.strip() + "\n",
    encoding="utf-8"
)

print("UPDATED: app/routes/customers.py")
print("\\nCustomer Management implementation completed!")
