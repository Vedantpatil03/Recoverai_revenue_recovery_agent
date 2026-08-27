from app.database.connection import db


user = {
    "user_id": "USR001",
    "name": "RecoverAI Admin",
    "email": "admin@recoverai.com",
    "role": "merchant_admin",
    "merchant_id": "MER001",
    "is_active": True
}

result = db.users.insert_one(user)

print("User inserted successfully!")
print("Inserted ID:", result.inserted_id)