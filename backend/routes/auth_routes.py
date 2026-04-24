from fastapi import APIRouter, HTTPException, Depends
from schemas.user_schema import UserCreate, UserLogin, Token
from services.auth_service import register_user, authenticate_user, get_user_by_email
from utils.security import decode_access_token
from config.logger import logger
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix='/api/auth', tags=['auth'])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')

# 🔥 FIXED ADMIN EMAIL
ADMIN_EMAIL = "adityatiwari2044@gmail.com"


# ================= REGISTER =================
@router.post('/register', response_model=Token)
async def register(user: UserCreate):
    try:
        logger.info(f"Registration attempt: {user.email}")
        
        existing_user = await get_user_by_email(user.email)
        if existing_user:
            raise HTTPException(status_code=400, detail='Email already registered')
        
        await register_user(user)
        
        access_token = await authenticate_user(
            UserLogin(email=user.email, password=user.password)
        )
        
        return {
            'access_token': access_token,
            'token_type': 'bearer'
        }
        
    except HTTPException:
        raise
    except ValueError as ex:
        raise HTTPException(status_code=400, detail=str(ex))
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail='Registration failed')


# ================= LOGIN =================
@router.post('/login')
async def login(user: UserLogin):
    try:
        logger.info(f"Login attempt: {user.email}")
        
        token = await authenticate_user(user)
        if not token:
            raise HTTPException(status_code=401, detail='Invalid email or password')
        
        # Fetch user to get role
        db_user = await get_user_by_email(user.email)
        if not db_user:
            raise HTTPException(status_code=404, detail='User not found')
        
        # 🔥 Get role from database
        user_role = str(db_user.role.value) if hasattr(db_user.role, 'value') else str(db_user.role)
        
        return {
            'access_token': token,
            'token_type': 'bearer',
            'user': {
                'email': db_user.email,
                'full_name': db_user.full_name,
                'role': user_role,  # 🔥 Include role
                'id': str(db_user.id),
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail='Login failed')


# ================= CURRENT USER =================
@router.get('/me')
async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = decode_access_token(token)
        if not payload or 'sub' not in payload:
            raise HTTPException(status_code=401, detail='Invalid token')
        
        user = await get_user_by_email(payload['sub'])
        if not user:
            raise HTTPException(status_code=404, detail='User not found')
        
        # 🔥 Get role from database
        user_role = str(user.role.value) if hasattr(user.role, 'value') else str(user.role)
        
        return {
            'id': str(user.id),
            'email': user.email,
            'full_name': user.full_name,
            'role': user_role,  # 🔥 Include role
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Auth error: {str(e)}")
        raise HTTPException(status_code=401, detail='Authentication failed')


# ================= ADMIN PROTECTION =================
def get_current_admin(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    if payload.get("sub") != ADMIN_EMAIL:
        raise HTTPException(
            status_code=403,
            detail="You are not admin"
        )

    return payload


# ================= SAMPLE ADMIN ROUTE =================
@router.get('/admin/dashboard')
async def admin_dashboard(current_user=Depends(get_current_admin)):
    return {"message": "Welcome Admin 🔥"}