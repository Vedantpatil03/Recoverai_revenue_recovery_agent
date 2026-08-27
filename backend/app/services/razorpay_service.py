import razorpay

from app.config.settings import (
    RAZORPAY_KEY_ID,
    RAZORPAY_KEY_SECRET
)


client = razorpay.Client(
    auth=(
        RAZORPAY_KEY_ID,
        RAZORPAY_KEY_SECRET
    )
)


def create_order(
    amount: float,
    currency: str,
    receipt: str
):

    order_data = {
        "amount": int(amount * 100),
        "currency": currency,
        "receipt": receipt
    }

    order = client.order.create(
        data=order_data
    )

    return order