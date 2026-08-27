from app.database.connection import db


def create_transaction(transaction_data: dict):
    result = db.transactions.insert_one(transaction_data)

    return {
        "message": "Transaction created successfully",
        "transaction_id": transaction_data["transaction_id"],
        "database_id": str(result.inserted_id)
    }