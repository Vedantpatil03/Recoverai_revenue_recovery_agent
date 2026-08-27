from app.database.connection import db


def create_customer(customer_data: dict):
    result = db.customers.insert_one(customer_data)

    return {
        "message": "Customer created successfully",
        "customer_id": customer_data["customer_id"],
        "database_id": str(result.inserted_id)
    }