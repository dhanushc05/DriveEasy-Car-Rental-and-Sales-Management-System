
from pathlib import Path

BASE = Path(__file__).resolve().parent

app_dir = BASE / "app"
upload_dir = BASE / "uploads" / "cars"
upload_dir.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# 1. CAR SERVICE
# -------------------------------------------------

service_code = '''
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.car import Car
from app.models.branch import Branch
from app.models.car_image import CarImage


class CarService:

    @staticmethod
    def create(db: Session, data):
        branch = db.query(Branch).filter(
            Branch.id == data.branch_id,
            Branch.is_active == True
        ).first()

        if branch is None:
            raise ValueError("Active branch not found")

        registration = data.registration_number.strip().upper()

        if db.query(Car).filter(
            Car.registration_number == registration
        ).first():
            raise ValueError("Registration number already exists")

        values = data.model_dump()
        values["registration_number"] = registration

        car = Car(**values)
        db.add(car)
        db.commit()
        db.refresh(car)

        return car

    @staticmethod
    def get_by_id(db: Session, car_id: int):
        return db.query(Car).filter(Car.id == car_id).first()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Car).offset(skip).limit(limit).all()

    @staticmethod
    def get_customer_cars(db: Session, skip=0, limit=100):
        return db.query(Car).filter(
            Car.status == "available",
            (Car.rental_enabled == True) | (Car.sales_enabled == True)
        ).offset(skip).limit(limit).all()

    @staticmethod
    def search(
        db: Session,
        brand=None,
        fuel_type=None,
        transmission=None,
        min_price=None,
        max_price=None,
        branch_id=None,
        purpose=None
    ):
        query = db.query(Car).filter(Car.status == "available")

        if purpose == "rental":
            query = query.filter(Car.rental_enabled == True)
        elif purpose == "sales":
            query = query.filter(Car.sales_enabled == True)
        elif purpose is None:
            query = query.filter(
                (Car.rental_enabled == True) | (Car.sales_enabled == True)
            )

        if brand:
            query = query.filter(Car.brand.ilike(f"%{brand}%"))

        if fuel_type:
            query = query.filter(Car.fuel_type.ilike(f"%{fuel_type}%"))

        if transmission:
            query = query.filter(
                Car.transmission.ilike(f"%{transmission}%")
            )

        if min_price is not None:
            query = query.filter(Car.price_per_day >= min_price)

        if max_price is not None:
            query = query.filter(Car.price_per_day <= max_price)

        if branch_id is not None:
            query = query.filter(Car.branch_id == branch_id)

        return query.all()

    @staticmethod
    def update(db: Session, car: Car, data):
        updates = data.model_dump(exclude_unset=True)

        if "branch_id" in updates and updates["branch_id"] is not None:
            branch = db.query(Branch).filter(
                Branch.id == updates["branch_id"],
                Branch.is_active == True
            ).first()

            if branch is None:
                raise ValueError("Active branch not found")

        if "registration_number" in updates:
            registration = updates["registration_number"].strip().upper()

            duplicate = db.query(Car).filter(
                Car.registration_number == registration,
                Car.id != car.id
            ).first()

            if duplicate:
                raise ValueError("Registration number already exists")

            updates["registration_number"] = registration

        for key, value in updates.items():
            setattr(car, key, value)

        db.commit()
        db.refresh(car)
        return car

    @staticmethod
    def delete(db: Session, car: Car):
        db.delete(car)
        db.commit()

    @staticmethod
    def get_images(db: Session, car_id: int):
        return db.query(CarImage).filter(
            CarImage.car_id == car_id
        ).order_by(CarImage.display_order, CarImage.id).all()

    @staticmethod
    def add_image(db: Session, car_id, image_url, is_primary, display_order):
        if is_primary:
            db.query(CarImage).filter(
                CarImage.car_id == car_id
            ).update({"is_primary": False})

        image = CarImage(
            car_id=car_id,
            image_url=image_url,
            is_primary=is_primary,
            display_order=display_order
        )

        db.add(image)
        db.commit()
        db.refresh(image)
        return image
'''

(app_dir / "services" / "car_service.py").write_text(
    service_code.strip() + "\\n", encoding="utf-8"
)


# -------------------------------------------------
# 2. CAR ROUTES
# -------------------------------------------------

route_code = '''
from pathlib import Path
from uuid import uuid4
from io import BytesIO

from fastapi import (
    APIRouter, Depends, HTTPException, Query,
    UploadFile, File, status
)
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from PIL import Image, UnidentifiedImageError

from app.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User
from app.schemas.car import CarCreate, CarUpdate, CarResponse
from app.schemas.car_image import CarImageResponse
from app.services.car_service import CarService

router = APIRouter()

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "cars"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/", response_model=CarResponse, status_code=201)
def create_car(
    data: CarCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    try:
        return CarService.create(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Car registration already exists")


@router.get("/", response_model=list[CarResponse])
def get_cars(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff", "customer"))
):
    if current_user.role == "admin":
        return CarService.get_all(db, skip, limit)

    return CarService.get_customer_cars(db, skip, limit)


@router.get("/search", response_model=list[CarResponse])
def search_cars(
    brand: str | None = None,
    fuel_type: str | None = None,
    transmission: str | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    branch_id: int | None = Query(None, gt=0),
    purpose: str | None = Query(None, pattern="^(rental|sales)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff", "customer"))
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="Minimum price cannot exceed maximum price")

    return CarService.search(
        db,
        brand,
        fuel_type,
        transmission,
        min_price,
        max_price,
        branch_id,
        purpose
    )


@router.get("/{car_id}/images", response_model=list[CarImageResponse])
def get_car_images(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff", "customer"))
):
    car = CarService.get_by_id(db, car_id)

    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    return CarService.get_images(db, car_id)


@router.post("/{car_id}/images", response_model=CarImageResponse, status_code=201)
async def upload_car_image(
    car_id: int,
    file: UploadFile = File(...),
    is_primary: bool = False,
    display_order: int = 0,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    car = CarService.get_by_id(db, car_id)

    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    extension = ALLOWED_TYPES.get(file.content_type)

    if extension is None:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WEBP images are supported"
        )

    content = await file.read()

    if not content or len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must be between 1 byte and 5 MB"
        )

    try:
        image = Image.open(BytesIO(content))
        image.verify()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=415, detail="Invalid image file")

    filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / filename

    try:
        file_path.write_bytes(content)

        image_record = CarService.add_image(
            db,
            car_id,
            f"/uploads/cars/{filename}",
            is_primary,
            display_order
        )

        return image_record

    except Exception:
        db.rollback()
        if file_path.exists():
            file_path.unlink()
        raise
    finally:
        await file.close()


@router.get("/{car_id}", response_model=CarResponse)
def get_car(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff", "customer"))
):
    car = CarService.get_by_id(db, car_id)

    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    if current_user.role != "admin" and car.status != "available":
        raise HTTPException(status_code=404, detail="Car not found")

    if current_user.role != "admin" and not (
        car.rental_enabled or car.sales_enabled
    ):
        raise HTTPException(status_code=404, detail="Car not found")

    return car


@router.patch("/{car_id}", response_model=CarResponse)
def update_car(
    car_id: int,
    data: CarUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    car = CarService.get_by_id(db, car_id)

    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    try:
        return CarService.update(db, car, data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Car update conflict")


@router.delete("/{car_id}", status_code=200)
def delete_car(
    car_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    car = CarService.get_by_id(db, car_id)

    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    try:
        CarService.delete(db, car)
        return {"message": "Car deleted successfully"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This car is linked to existing bookings, rentals or sales and cannot be deleted"
        )


@router.get("/health")
def car_health():
    return {"status": "success", "module": "cars"}
'''

(app_dir / "routes" / "cars.py").write_text(
    route_code.strip() + "\\n", encoding="utf-8"
)


# -------------------------------------------------
# 3. STATIC IMAGE SERVING IN MAIN
# -------------------------------------------------

main_file = app_dir / "main.py"
main_text = main_file.read_text(encoding="utf-8")

if "StaticFiles" not in main_text:
    main_text = main_text.replace(
        "from fastapi import FastAPI, HTTPException",
        "from fastapi import FastAPI, HTTPException\\nfrom fastapi.staticfiles import StaticFiles\\nfrom pathlib import Path"
    )

if 'app.mount("/uploads"' not in main_text:
    mount_code = '''
    
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
'''
    main_text = main_text.replace(
        '    version="1.0.0"\\n)',
        '    version="1.0.0"\\n)' + mount_code
    )

main_file.write_text(main_text, encoding="utf-8")

print("Car Management implementation completed!")
print("Created: app/services/car_service.py")
print("Updated: app/routes/cars.py")
print("Updated: app/main.py")
print("Car image upload folder prepared.")
