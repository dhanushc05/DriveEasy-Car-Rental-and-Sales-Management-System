
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.review import Review
from app.models.customer import Customer
from app.models.booking import Booking
from app.models.sales_order import SalesOrder


class ReviewService:

    @staticmethod
    def create_review(db: Session, customer_id: int, data):

        # Check customer
        customer = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if not customer:
            raise ValueError("Customer not found")

        # Exactly one order reference is required
        if (data.booking_id is None) == (data.sales_order_id is None):
            raise ValueError(
                "Provide either booking_id or sales_order_id"
            )

        # Validate rental booking
        if data.booking_id is not None:

            booking = db.query(Booking).filter(
                Booking.id == data.booking_id
            ).first()

            if not booking:
                raise ValueError("Booking not found")

            if booking.customer_id != customer_id:
                raise ValueError("This booking does not belong to you")

            if booking.car_id != data.car_id:
                raise ValueError("Car does not match the booking")

            if booking.status.lower() not in ["completed", "returned"]:
                raise ValueError(
                    "You can review only completed or returned bookings"
                )

            existing = db.query(Review).filter(
                Review.booking_id == data.booking_id,
                Review.customer_id == customer_id
            ).first()

        # Validate sales order
        else:

            order = db.query(SalesOrder).filter(
                SalesOrder.id == data.sales_order_id
            ).first()

            if not order:
                raise ValueError("Sales order not found")

            if order.customer_id != customer_id:
                raise ValueError("This sales order does not belong to you")

            if order.car_id != data.car_id:
                raise ValueError("Car does not match the sales order")

            if order.status.lower() not in ["completed", "delivered"]:
                raise ValueError(
                    "You can review only completed or delivered orders"
                )

            existing = db.query(Review).filter(
                Review.sales_order_id == data.sales_order_id,
                Review.customer_id == customer_id
            ).first()

        if existing:
            raise ValueError("You have already reviewed this order")

        review = Review(
            customer_id=customer_id,
            car_id=data.car_id,
            booking_id=data.booking_id,
            sales_order_id=data.sales_order_id,
            rating=data.rating,
            title=data.title,
            comment=data.comment,
            status="pending"
        )

        db.add(review)
        db.commit()
        db.refresh(review)

        return review

    @staticmethod
    def get_review_by_id(db: Session, review_id: int):

        return db.query(Review).filter(
            Review.id == review_id
        ).first()

    @staticmethod
    def get_customer_reviews(db: Session, customer_id: int):

        return db.query(Review).filter(
            Review.customer_id == customer_id
        ).order_by(Review.created_at.desc()).all()

    @staticmethod
    def get_car_reviews(db: Session, car_id: int):

        return db.query(Review).filter(
            Review.car_id == car_id,
            Review.status == "approved"
        ).order_by(Review.created_at.desc()).all()

    @staticmethod
    def get_all_reviews(db: Session):

        return db.query(Review).order_by(
            Review.created_at.desc()
        ).all()

    @staticmethod
    def update_review(
        db: Session,
        review_id: int,
        customer_id: int,
        data
    ):

        review = db.query(Review).filter(
            Review.id == review_id,
            Review.customer_id == customer_id
        ).first()

        if not review:
            raise ValueError("Review not found or access denied")

        if review.status == "approved":
            raise ValueError(
                "Approved reviews cannot be edited"
            )

        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(review, key, value)

        db.commit()
        db.refresh(review)

        return review

    @staticmethod
    def delete_review(
        db: Session,
        review_id: int,
        customer_id: int
    ):

        review = db.query(Review).filter(
            Review.id == review_id,
            Review.customer_id == customer_id
        ).first()

        if not review:
            raise ValueError("Review not found or access denied")

        db.delete(review)
        db.commit()

        return {"message": "Review deleted successfully"}

    @staticmethod
    def moderate_review(
        db: Session,
        review_id: int,
        status: str
    ):

        review = db.query(Review).filter(
            Review.id == review_id
        ).first()

        if not review:
            raise ValueError("Review not found")

        if status not in ["pending", "approved", "rejected"]:
            raise ValueError("Invalid review status")

        review.status = status

        db.commit()
        db.refresh(review)

        return review

    @staticmethod
    def get_car_average_rating(db: Session, car_id: int):

        result = db.query(
            func.avg(Review.rating),
            func.count(Review.id)
        ).filter(
            Review.car_id == car_id,
            Review.status == "approved"
        ).first()

        average_rating = result[0]
        total_reviews = result[1]

        return {
            "car_id": car_id,
            "average_rating": round(float(average_rating), 2)
            if average_rating is not None else 0,
            "total_reviews": total_reviews
        }
