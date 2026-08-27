from app.database.connection import db


def create_merchant(merchant_data: dict):
    result = db.merchants.insert_one(merchant_data)

    return {
        "message": "Merchant created successfully",
        "merchant_id": merchant_data["merchant_id"],
        "database_id": str(result.inserted_id)
    }