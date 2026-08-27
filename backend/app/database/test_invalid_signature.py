import requests


URL = "http://127.0.0.1:8000/payments/razorpay/verify"

# Get these TWO values from MongoDB → payments → PAY001
razorpay_order_id = "order_TTfi1aqVcszCp0"
razorpay_payment_id = "pay_TTfqPze8ELwZcM"

# Intentionally fake signature
razorpay_signature = "fake_signature_123456789"


payload = {
    "razorpay_order_id": razorpay_order_id,
    "razorpay_payment_id": razorpay_payment_id,
    "razorpay_signature": razorpay_signature
}


print("\n==============================")
print("INVALID SIGNATURE TEST")
print("==============================\n")


response = requests.post(
    URL,
    params=payload
)

print("HTTP Status:", response.status_code)
print("Response:", response.json())


print("\n==============================")
print("TEST COMPLETE")
print("==============================")