from app.database.connection import db
from app.services.payment_service import create_payment


# =========================================================
# RecoverAI Agent Test - PAY010
# =========================================================

print()
print("========================================")
print("RECOVERAI AGENT TEST - PAY010")
print("========================================")


# =========================================================
# 1. Create PAY010
# =========================================================

payment_data = {

    "payment_id": "PAY010",

    "merchant_id": "MER001",

    "customer_id": "CUS001",

    "amount": 2499,

    "currency": "INR",

    "status": "failed",

    "failure_reason": "temporary_failure",

    "attempt_number": 1
}


try:

    result = create_payment(
        payment_data
    )

    print()
    print("PAY010:")
    print(result)


except Exception as error:

    print()
    print("❌ PAY010 creation failed")
    print(error)

    raise


# =========================================================
# 2. Verify PAY010 in MongoDB
# =========================================================

payment = db.payments.find_one({

    "payment_id": "PAY010"

})


print()
print("PAY010 DATABASE RECORD:")
print(payment)


# =========================================================
# 3. Verification
# =========================================================

if payment:

    print()
    print("========================================")
    print("PAY010 CREATION COMPLETE")
    print("========================================")

else:

    print()
    print("========================================")
    print("❌ PAY010 WAS NOT FOUND")
    print("========================================")