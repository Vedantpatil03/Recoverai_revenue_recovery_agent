from app.database.connection import db


def create_recovery_action(action_data: dict):
    result = db.recovery_actions.insert_one(action_data)

    return {
        "message": "Recovery action created successfully",
        "action_id": action_data["action_id"],
        "database_id": str(result.inserted_id)
    }