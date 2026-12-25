
from decimal import Decimal

import razorpay

from app.config import settings


def get_razorpay_client():
    """Create and return an authenticated Razorpay client."""

    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        raise ValueError("Razorpay credentials are not configured.")

    return razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )


def create_razorpay_order(
    amount: Decimal,
    receipt: str
):
    """Create a Razorpay order. Amount is supplied in INR."""

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    amount_in_paise = int(amount * 100)

    client = get_razorpay_client()

    order_data = {
        "amount": amount_in_paise,
        "currency": "INR",
        "receipt": receipt
    }

    return client.order.create(data=order_data)


def verify_razorpay_signature(
    order_id: str,
    payment_id: str,
    signature: str
) -> bool:
    """Verify the payment signature received from Razorpay."""

    if not order_id or not payment_id or not signature:
        return False

    client = get_razorpay_client()

    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        })
        return True

    except razorpay.errors.SignatureVerificationError:
        return False

def fetch_razorpay_payment(payment_id: str):
    """Fetch payment details directly from Razorpay."""
    client = get_razorpay_client()
    return client.payment.fetch(payment_id)
