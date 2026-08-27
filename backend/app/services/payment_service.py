from app.database.connection import db


def create_payment(payment_data: dict):
    result = db.payments.insert_one(payment_data)

    return {
        "message": "Payment created successfully",
        "payment_id": payment_data["payment_id"],
        "database_id": str(result.inserted_id)
    }