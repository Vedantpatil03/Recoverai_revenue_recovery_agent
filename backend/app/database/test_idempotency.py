import requests


URL = "http://127.0.0.1:8000/payments/razorpay/verify"


# Use the SAME values from the successful Razorpay payment
razorpay_order_id = "PASTE_ORDER_ID_HERE"
razorpay_payment_id = "PASTE_PAYMENT_ID_HERE"
razorpay_signature = "PASTE_SIGNATURE_HERE"


payload = {
    "razorpay_order_id": razorpay_order_id,
    "razorpay_payment_id": razorpay_payment_id,
    "razorpay_signature": razorpay_signature
}


print("\n==============================")
print("IDEMPOTENCY TEST")
print("==============================\n")


# ---------------------------------------------------------
# FIRST VERIFICATION REQUEST
# ---------------------------------------------------------

print("Sending verification request #1...")

response1 = requests.post(
    URL,
    params=payload
)

print("Status:", response1.status_code)
print("Response:", response1.json())


# ---------------------------------------------------------
# SECOND IDENTICAL VERIFICATION REQUEST
# ---------------------------------------------------------

print("\nSending SAME verification request #2...")

response2 = requests.post(
    URL,
    params=payload
)

print("Status:", response2.status_code)
print("Response:", response2.json())


print("\n==============================")
print("IDEMPOTENCY TEST COMPLETE")
print("==============================")