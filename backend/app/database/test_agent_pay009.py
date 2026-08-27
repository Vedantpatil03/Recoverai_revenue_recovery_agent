from app.database.connection import db
from app.services.payment_service import create_payment


print("\n========================================")
print("RECOVERAI AGENT ESCALATION TEST - PAY009")
print("========================================\n")


# =========================================================
# Create a fresh failed payment
# =========================================================

payment = {
    "payment_id": "PAY009",
    "transaction_id": "TXN009",
    "merchant_id": "MER001",
    "customer_id": "CUS001",

    "amount": 2499,
    "currency": "INR",

    "payment_method": "upi",

    "status": "failed",

    "failure_reason": "temporary_failure",

    # IMPORTANT:
    # Third failed attempt
    "attempt_number": 3
}


# =========================================================
# Create payment
# =========================================================

result = create_payment(payment)


print("PAY009:")
print(result)


# =========================================================
# Verify payment
# =========================================================

created_payment = db.payments.find_one({
    "payment_id": "PAY009"
})


print("\nPAY009 DATABASE RECORD:")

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

    print(
        "PAY009 was not found in MongoDB."
    )


print("\n========================================")
print("PAY009 CREATION COMPLETE")
print("========================================")