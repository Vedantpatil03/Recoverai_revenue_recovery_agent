from app.database.connection import db


def create_audit_log(log_data: dict):
    result = db.audit_logs.insert_one(log_data)

    return {
        "message": "Audit log created successfully",
        "audit_id": log_data["audit_id"],
        "database_id": str(result.inserted_id)
    }