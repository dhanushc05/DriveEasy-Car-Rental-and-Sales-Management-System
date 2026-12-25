
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.pricing_rule import PricingRule
from app.models.car import Car
from app.models.branch import Branch


class PricingService:

    @staticmethod
    def create_rule(db: Session, data):

        if data.end_date < data.start_date:
            raise ValueError("End date must be after start date")

        if data.pricing_type not in ["percentage", "fixed"]:
            raise ValueError(
                "Pricing type must be percentage or fixed"
            )

        if data.pricing_type == "percentage":
            if data.adjustment_value < -100:
                raise ValueError(
                    "Percentage adjustment cannot be less than -100"
                )

        if data.car_id is not None:
            car = db.query(Car).filter(
                Car.id == data.car_id
            ).first()

            if car is None:
                raise ValueError("Car not found")

        if data.branch_id is not None:
            branch = db.query(Branch).filter(
                Branch.id == data.branch_id
            ).first()

            if branch is None:
                raise ValueError("Branch not found")

        rule = PricingRule(**data.model_dump())

        try:
            db.add(rule)
            db.commit()
            db.refresh(rule)
            return rule
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(db: Session, rule_id: int):
        return db.query(PricingRule).filter(
            PricingRule.id == rule_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(PricingRule).order_by(
            PricingRule.priority.desc()
        ).offset(skip).limit(limit).all()

    @staticmethod
    def update_rule(db: Session, rule, data):

        update_data = data.model_dump(exclude_unset=True)

        if "start_date" in update_data or "end_date" in update_data:
            start = update_data.get("start_date", rule.start_date)
            end = update_data.get("end_date", rule.end_date)

            if end < start:
                raise ValueError("End date must be after start date")

        if "pricing_type" in update_data:
            if update_data["pricing_type"] not in [
                "percentage", "fixed"
            ]:
                raise ValueError(
                    "Pricing type must be percentage or fixed"
                )

        for key, value in update_data.items():
            setattr(rule, key, value)

        try:
            db.commit()
            db.refresh(rule)
            return rule
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete_rule(db: Session, rule):
        try:
            db.delete(rule)
            db.commit()
            return True
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def calculate_rental_price(
        daily_rate: Decimal,
        days: int
    ):
        if days <= 0:
            raise ValueError(
                "Rental days must be greater than zero"
            )

        return daily_rate * days

    @staticmethod
    def calculate_discount(
        amount: Decimal,
        discount_percentage: Decimal
    ):
        if amount < 0 or not Decimal("0") <= discount_percentage <= Decimal("100"):
            raise ValueError(
                "Invalid amount or discount percentage"
            )

        return amount * discount_percentage / Decimal("100")

    @staticmethod
    def calculate_dynamic_price(
        db: Session,
        car_id: int,
        branch_id: int,
        daily_rate: Decimal,
        booking_date: date
    ):

        rules = db.query(PricingRule).filter(
            PricingRule.is_active == True,
            PricingRule.start_date <= booking_date,
            PricingRule.end_date >= booking_date
        ).order_by(
            PricingRule.priority.desc()
        ).all()

        matching_rule = None

        for rule in rules:
            if rule.car_id is not None and rule.car_id != car_id:
                continue

            if rule.branch_id is not None and rule.branch_id != branch_id:
                continue

            matching_rule = rule
            break

        if matching_rule is None:
            return {
                "original_daily_rate": daily_rate,
                "adjusted_daily_rate": daily_rate,
                "applied_rule": None
            }

        adjustment = Decimal(str(matching_rule.adjustment_value))

        if matching_rule.pricing_type == "percentage":
            final_rate = daily_rate + (
                daily_rate * adjustment / Decimal("100")
            )

        elif matching_rule.pricing_type == "fixed":
            final_rate = daily_rate + adjustment

        else:
            raise ValueError("Invalid pricing rule type")

        if final_rate < 0:
            raise ValueError("Final price cannot be negative")

        return {
            "original_daily_rate": daily_rate,
            "adjusted_daily_rate": final_rate,
            "applied_rule": matching_rule.rule_name
        }
