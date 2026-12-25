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