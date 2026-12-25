
from sqlalchemy.orm import Session

from app.models.recommendation import Recommendation
from app.models.car import Car


class RecommendationService:

    @staticmethod
    def generate_recommendations(
        db: Session,
        customer_id: int | None,
        preferences: dict
    ):
        query = db.query(Car)

        # Filter by brand
        if preferences.get("brand"):
            query = query.filter(
                Car.brand.ilike(f"%{preferences['brand']}%")
            )

        # Filter by fuel type
        if preferences.get("fuel_type"):
            query = query.filter(
                Car.fuel_type == preferences["fuel_type"]
            )

        # Filter by transmission
        if preferences.get("transmission"):
            query = query.filter(
                Car.transmission == preferences["transmission"]
            )

        # Filter by seating capacity
        if preferences.get("seating_capacity"):
            query = query.filter(
                Car.seating_capacity >= preferences["seating_capacity"]
            )

        # Filter by maximum daily budget
        if preferences.get("max_daily_price"):
            query = query.filter(
                Car.price_per_day <= preferences["max_daily_price"]
            )

        # Only available cars
        query = query.filter(Car.status == "available")

        cars = query.limit(10).all()

        recommended_car_ids = [car.id for car in cars]

        explanation = (
            f"Found {len(cars)} cars matching your preferences."
            if cars else
            "No cars currently match your preferences."
        )

        recommendation = Recommendation(
            customer_id=customer_id,
            preferences=preferences,
            recommended_car_ids=recommended_car_ids,
            recommendation_type="rule_based",
            explanation=explanation
        )

        try:
            db.add(recommendation)
            db.commit()
            db.refresh(recommendation)
            return recommendation
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_customer_recommendations(
        db: Session,
        customer_id: int
    ):
        return db.query(Recommendation).filter(
            Recommendation.customer_id == customer_id
        ).order_by(
            Recommendation.created_at.desc()
        ).all()
