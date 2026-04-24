from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from config.settings import settings

# 🔐 Password hashing config
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


# ================= HASH PASSWORD =================
def hash_password(password: str) -> str:
    # 🔐 FIX: bcrypt has a 72-byte limit
    return pwd_context.hash(password[:72])


# ================= VERIFY PASSWORD =================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    # 🔐 FIX: bcrypt has a 72-byte limit
    return pwd_context.verify(plain_password[:72], hashed_password)


# ================= CREATE ACCESS TOKEN =================
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT token.
    data must include: {"sub": email}
    """
    to_encode = data.copy()

    # ⏱ expiry
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({'exp': expire})

    # 🔥 encode JWT
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


# ================= DECODE ACCESS TOKEN =================
def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode JWT token and return payload.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        # 🔥 IMPORTANT CHECK
        if 'sub' not in payload:
            return None

        return payload

    except JWTError:
        return None