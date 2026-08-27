from app.services.razorpay_service import create_order


order = create_order(
    amount=2499,
    currency="INR",
    receipt="REC001"
)

print("Razorpay Order Created")
print("Order ID:", order["id"])
print("Amount:", order["amount"])
print("Currency:", order["currency"])
