from app.database.connection import db


def create_policy(policy_data: dict):
    result = db.policies.insert_one(policy_data)

    return {
        "message": "Policy created successfully",
        "policy_id": policy_data["policy_id"],
        "database_id": str(result.inserted_id)
    }