
from pathlib import Path

SERVICE_DIR = Path("app/services")
SERVICE_DIR.mkdir(parents=True, exist_ok=True)

services = {
    "base_service.py": '''from sqlalchemy.orm import Session


class BaseService:

    def __init__(self, model):
        self.model = model

    def get_by_id(self, db: Session, record_id: int):
        return db.query(self.model).filter(
            self.model.id == record_id
        ).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 100):
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, data):
        record_data = data.model_dump()
        new_record = self.model(**record_data)

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return new_record

    def update(self, db: Session, record, data):
        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(record, key, value)

        db.commit()
        db.refresh(record)

        return record

    def delete(self, db: Session, record):
        db.delete(record)
        db.commit()
'''
}

created = 0
skipped = 0

for filename, content in services.items():
    file_path = SERVICE_DIR / filename

    if file_path.exists():
        print(f"SKIPPED: {filename} already exists")
        skipped += 1
        continue

    file_path.write_text(content, encoding="utf-8")
    print(f"CREATED: {filename}")
    created += 1

print("\nService generation completed!")
print(f"Created: {created}")
print(f"Skipped: {skipped}")
