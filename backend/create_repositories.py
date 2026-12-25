
from pathlib import Path

REPOSITORY_DIR = Path("app/repositories")
REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)

repositories = {
    "rental": "Rental",
    "inspection": "Inspection",
    "damage": "Damage",
    "maintenance": "Maintenance",
    "sales_order": "SalesOrder",
    "payment": "Payment",
    "invoice": "Invoice",
    "coupon": "Coupon",
    "coupon_redemption": "CouponRedemption",
    "review": "Review",
    "pricing_rule": "PricingRule",
    "audit_log": "AuditLog",
    "notification": "Notification",
    "car_comparison": "CarComparison",
    "car_comparison_item": "CarComparisonItem",
    "recommendation": "Recommendation",
    "car_image": "CarImage",
}

template = '''from sqlalchemy.orm import Session

from app.models.{module} import {model}


class {class_name}Repository:

    @staticmethod
    def get_by_id(db: Session, record_id: int):
        return db.query({model}).filter(
            {model}.id == record_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query({model}).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, data: dict):
        new_record = {model}(**data)

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return new_record

    @staticmethod
    def update(db: Session, record, update_data: dict):
        for key, value in update_data.items():
            setattr(record, key, value)

        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def delete(db: Session, record):
        db.delete(record)
        db.commit()
'''

created = 0
skipped = 0

for module, model in repositories.items():
    file_path = REPOSITORY_DIR / f"{module}_repository.py"

    if file_path.exists():
        print(f"SKIPPED: {file_path.name} already exists")
        skipped += 1
        continue

    class_name = "".join(
        word.capitalize() for word in module.split("_")
    )

    content = template.format(
        module=module,
        model=model,
        class_name=class_name
    )

    file_path.write_text(content, encoding="utf-8")

    print(f"CREATED: {file_path.name}")
    created += 1

print("\nRepository generation completed!")
print(f"Created: {created}")
print(f"Skipped: {skipped}")
