from typing import Optional
from config.database import db_manager
from utils.security import hash_password, verify_password, create_access_token
from models.user_model import UserInDB
from schemas.user_schema import UserCreate, UserLogin

# 🔥 FIXED ADMIN EMAIL
ADMIN_EMAIL = "adityatiwari2044@gmail.com"


# ================= GET USER =================
async def get_user_by_email(email: str) -> Optional[UserInDB]:
    db = db_manager.get_db()

    if db is None:
        raise RuntimeError("Database not connected")

    user = await db["users"].find_one({'email': email})

    if user:
        user['_id'] = str(user['_id'])
        return UserInDB(**user)

    return None


# ================= REGISTER USER =================
async def register_user(user_data: UserCreate) -> dict:
    db = db_manager.get_db()

    if db is None:
        raise RuntimeError("Database not connected")

    existing = await db["users"].find_one({'email': user_data.email})

    if existing:
        raise ValueError('Email already registered')

    hashed_password = hash_password(user_data.password)

    # 🔥 Set role: admin if matching ADMIN_EMAIL, otherwise user
    role = "admin" if user_data.email == ADMIN_EMAIL else "user"

    user_doc = {
        'email': user_data.email,
        'full_name': user_data.full_name,
        'hashed_password': hashed_password,
        'role': role,
        'status': 'active',
        'created_at': __import__('datetime').datetime.utcnow(),
    }

    result = await db["users"].insert_one(user_doc)

    user_doc['id'] = str(result.inserted_id)

    return user_doc


# ================= LOGIN USER =================
async def authenticate_user(user_data: UserLogin) -> Optional[str]:
    db = db_manager.get_db()

    if db is None:
        raise RuntimeError("Database not connected")

    user = await db["users"].find_one({'email': user_data.email})

    if not user:
        return None

    if not verify_password(user_data.password, user['hashed_password']):
        return None

    # 🔥 INCLUDE ROLE IN JWT PAYLOAD
    role = user.get('role', 'user')  # Default to 'user' if not set
    
    payload = {
        'sub': user_data.email,
        'user_id': str(user['_id']),
        'role': role,  # 🔥 NEW: Include role in token
    }

    token = create_access_token(payload)

    return token