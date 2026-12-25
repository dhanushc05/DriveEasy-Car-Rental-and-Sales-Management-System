
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.coupon import Coupon
from app.models.coupon_redemption import CouponRedemption
from app.models.customer import Customer
from app.models.booking import Booking
from app.models.sales_order import SalesOrder


class CouponService:

    @staticmethod
    def create_coupon(db: Session, data):
        code = data.code.strip().upper()

        existing = db.query(Coupon).filter(
            Coupon.code == code
        ).first()

        if existing:
            raise ValueError("Coupon code already exists")

        if data.expiry_date < data.start_date:
            raise ValueError("Expiry date cannot be before start date")

        if data.discount_type == "percentage" and data.discount_value > 100:
            raise ValueError("Percentage discount cannot exceed 100")

        coupon = Coupon(
            code=code,
            description=data.description,
            discount_type=data.discount_type,
            discount_value=data.discount_value,
            minimum_order_amount=data.minimum_order_amount,
            maximum_discount_amount=data.maximum_discount_amount,
            start_date=data.start_date,
            expiry_date=data.expiry_date,
            usage_limit=data.usage_limit,
            usage_limit_per_customer=data.usage_limit_per_customer,
            is_active=data.is_active
        )

        db.add(coupon)
        db.commit()
        db.refresh(coupon)

        return coupon

    @staticmethod
    def get_all_coupons(db: Session):
        return db.query(Coupon).order_by(Coupon.id.desc()).all()

    @staticmethod
    def get_coupon_by_id(db: Session, coupon_id: int):
        return db.query(Coupon).filter(
            Coupon.id == coupon_id
        ).first()

    @staticmethod
    def get_valid_coupon(db: Session, code: str):
        today = date.today()

        return db.query(Coupon).filter(
            Coupon.code == code.strip().upper(),
            Coupon.is_active.is_(True),
            Coupon.start_date <= today,
            Coupon.expiry_date >= today
        ).first()

    @staticmethod
    def update_coupon(db: Session, coupon_id: int, data):
        coupon = CouponService.get_coupon_by_id(db, coupon_id)

        if not coupon:
            raise ValueError("Coupon not found")

        updates = data.model_dump(exclude_unset=True)

        for field, value in updates.items():
            setattr(coupon, field, value)

        if coupon.expiry_date < coupon.start_date:
            raise ValueError("Expiry date cannot be before start date")

        if coupon.discount_type == "percentage" and coupon.discount_value > 100:
            raise ValueError("Percentage discount cannot exceed 100")

        db.commit()
        db.refresh(coupon)

        return coupon

    @staticmethod
    def delete_coupon(db: Session, coupon_id: int):
        coupon = CouponService.get_coupon_by_id(db, coupon_id)

        if not coupon:
            raise ValueError("Coupon not found")

        redemption = db.query(CouponRedemption).filter(
            CouponRedemption.coupon_id == coupon_id
        ).first()

        if redemption:
            raise ValueError(
                "Cannot delete a coupon that has been redeemed"
            )

        db.delete(coupon)
        db.commit()

        return True

    @staticmethod
    def calculate_discount(coupon: Coupon, order_amount: Decimal):
        order_amount = Decimal(str(order_amount))

        if order_amount <= 0:
            raise ValueError("Order amount must be greater than zero")

        if order_amount < coupon.minimum_order_amount:
            raise ValueError("Minimum order amount not reached")

        if coupon.discount_type == "percentage":
            discount = (
                order_amount * coupon.discount_value / Decimal("100")
            )
        elif coupon.discount_type == "fixed":
            discount = coupon.discount_value
        else:
            raise ValueError("Invalid discount type")

        if coupon.maximum_discount_amount is not None:
            discount = min(
                discount,
                coupon.maximum_discount_amount
            )

        discount = min(discount, order_amount)

        return discount.quantize(Decimal("0.01"))

    @staticmethod
    def validate_coupon(
        db: Session,
        code: str,
        customer_id: int,
        order_amount: Decimal
    ):
        coupon = CouponService.get_valid_coupon(db, code)

        if not coupon:
            raise ValueError("Invalid, inactive or expired coupon")

        if (
            coupon.usage_limit is not None
            and coupon.used_count >= coupon.usage_limit
        ):
            raise ValueError("Coupon usage limit reached")

        customer = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if not customer:
            raise ValueError("Customer not found")

        customer_usage = db.query(CouponRedemption).filter(
            CouponRedemption.coupon_id == coupon.id,
            CouponRedemption.customer_id == customer_id
        ).count()

        if customer_usage >= coupon.usage_limit_per_customer:
            raise ValueError("Customer coupon usage limit reached")

        discount = CouponService.calculate_discount(
            coupon,
            order_amount
        )

        return {
            "coupon_id": coupon.id,
            "code": coupon.code,
            "order_amount": order_amount,
            "discount_amount": discount,
            "payable_amount": order_amount - discount
        }

    @staticmethod
    def redeem_coupon(
        db: Session,
        code: str,
        customer_id: int,
        booking_id: int = None,
        sales_order_id: int = None
    ):
        if (booking_id is None) == (sales_order_id is None):
            raise ValueError(
                "Provide either booking_id or sales_order_id"
            )

        coupon = CouponService.get_valid_coupon(db, code)

        if not coupon:
            raise ValueError("Invalid, inactive or expired coupon")

        # Lock coupon row to reduce concurrent usage-limit conflicts.
        coupon = db.query(Coupon).filter(
            Coupon.id == coupon.id
        ).with_for_update().first()

        if (
            coupon.usage_limit is not None
            and coupon.used_count >= coupon.usage_limit
        ):
            raise ValueError("Coupon usage limit reached")

        customer = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if not customer:
            raise ValueError("Customer not found")

        customer_usage = db.query(CouponRedemption).filter(
            CouponRedemption.coupon_id == coupon.id,
            CouponRedemption.customer_id == customer_id
        ).count()

        if customer_usage >= coupon.usage_limit_per_customer:
            raise ValueError("Customer coupon usage limit reached")

        if booking_id is not None:
            order = db.query(Booking).filter(
                Booking.id == booking_id,
                Booking.customer_id == customer_id
            ).first()

            if not order:
                raise ValueError("Booking not found for this customer")

            order_amount = Decimal(str(order.total_amount))

        else:
            order = db.query(SalesOrder).filter(
                SalesOrder.id == sales_order_id,
                SalesOrder.customer_id == customer_id
            ).first()

            if not order:
                raise ValueError("Sales order not found for this customer")

            order_amount = Decimal(str(order.total_amount))

        existing = db.query(CouponRedemption).filter(
            CouponRedemption.coupon_id == coupon.id,
            CouponRedemption.customer_id == customer_id,
            CouponRedemption.booking_id == booking_id,
            CouponRedemption.sales_order_id == sales_order_id
        ).first()

        if existing:
            raise ValueError("Coupon already redeemed for this order")

        discount = CouponService.calculate_discount(
            coupon,
            order_amount
        )

        redemption = CouponRedemption(
            coupon_id=coupon.id,
            customer_id=customer_id,
            booking_id=booking_id,
            sales_order_id=sales_order_id,
            discount_amount=discount
        )

        db.add(redemption)
        coupon.used_count += 1

        db.commit()
        db.refresh(redemption)

        return redemption
