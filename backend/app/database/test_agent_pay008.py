from app.database.connection import db
from app.services.payment_service import create_payment



print("RECOVERAI AGENT TEST - PAY008")



# =========================================================
# Create a fresh failed payment for Agent testing
# =========================================================

payment = {
    "payment_id": "PAY008",
    "transaction_id": "TXN008",
    "merchant_id": "MER001",
    "customer_id": "CUS001",

    "amount": 2499,
    "currency": "INR",

    "payment_method": "upi",

    "status": "failed",

    # Temporary failure
    "failure_reason": "temporary_failure",

    # First attempt
    "attempt_number": 1
}


# =========================================================
# Create payment
# =========================================================

result = create_payment(payment)


print("PAY008:")
print(result)


# =========================================================
# Verify payment exists in MongoDB
# =========================================================

created_payment = db.payments.find_one({
    "payment_id": "PAY008"
})


print("\nPAY008 DATABASE RECORD:")

if created_payment:

    print({
        "payment_id":
            created_payment.get("payment_id"),

        "status":
            created_payment.get("status"),

        "failure_reason":
            created_payment.get("failure_reason"),

        "attempt_number":
            created_payment.get("attempt_number"),

        "amount":
            created_payment.get("amount")
    })

else:

    print("PAY008 was not found in MongoDB.")


print("\n========================================")
print("PAY008 CREATION COMPLETE")
print("========================================")