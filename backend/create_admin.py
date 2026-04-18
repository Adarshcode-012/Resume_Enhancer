"""
Run once to create the admin user in MongoDB.
Usage: python create_admin.py
"""
import asyncio
from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext

MONGODB_URL = "mongodb+srv://mamleshva06_db_user:K8rVcRPEM5X0hU2r@cluster0.ff8qtnb.mongodb.net/?appName=Cluster0"
ADMIN_EMAIL = "admin@polishcv.com"
ADMIN_PASSWORD = "admin123"  # change after first login

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def main():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client["polishcv"]

    existing = await db.users.find_one({"email": ADMIN_EMAIL})
    if existing:
        print(f"Admin already exists: {ADMIN_EMAIL}")
        client.close()
        return

    doc = {
        "email": ADMIN_EMAIL,
        "password_hash": _pwd.hash(ADMIN_PASSWORD),
        "is_admin": True,
        "limits": {"resume": 999, "linkedin": 999, "readme": 999, "portfolio": 999},
        "usage": {
            "resume":    {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
            "linkedin":  {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
            "readme":    {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
            "portfolio": {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
        },
        "created_at": datetime.now(timezone.utc),
    }
    await db.users.insert_one(doc)
    print(f"Admin created: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
    print("IMPORTANT: Change the password after first login!")
    client.close()

asyncio.run(main())
