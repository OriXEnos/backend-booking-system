from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from .schemas import UserCreate, UserLogin, UserResponse, Token
from .service import AuthService


from .jwt import create_access_token, create_refresh_token, decode_token  
from .dependencies import RefreshTokenBearer, get_current_active_user  , oauth2_scheme
from .models import User
from src.config import settings


from fastapi.responses import JSONResponse
from datetime import datetime, timedelta

from .redis_client import add_jti_to_blocklist  



router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register ผู้ใช้ใหม่"""
    
    # ตรวจสอบว่า email ซ้ำหรือไม่
    existing_user = await AuthService.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # ตรวจสอบว่า username ซ้ำหรือไม่
    existing_username = await AuthService.get_user_by_username(db, user_data.username)
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # สร้าง user
    new_user = await AuthService.create_user(db, user_data)
    await db.commit()
    
    return new_user

@router.post("/login", response_model=Token)
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """Login ผู้ใช้"""
    
    # ตรวจสอบ user
    user = await AuthService.authenticate_user(
        db,
        user_data.email,
        user_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # ✅ สร้าง token data
    token_user_data = {
        "user_id": user.id,
        "email": user.email,
        "username": user.username,
        "is_admin": user.is_admin
    }
    
    # ✅ สร้าง access token
    access_token = create_access_token(
        user_data=token_user_data,
        expiry=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    # ✅ สร้าง refresh token
    refresh_token = create_refresh_token(user_data=token_user_data)
    
    # ✅ คืนค่า JSON response
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "Login successful",
            "access_token": access_token,
            "token_type": "bearer",
            "refresh_token": refresh_token,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "is_admin": user.is_admin
            }
        }
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_active_user)  # ✅ ใช้ dependency เพื่อดึง current user
):
    """ดึงข้อมูล user ปัจจุบัน (ต้องมี JWT ก่อน)"""
    return current_user  # ✅ แค่ return user ที่ได้จาก dependency


# ✅ เพิ่ม Refresh Token Endpoint
@router.get("/refresh")
async def refresh_access_token(
    token_data: dict = Depends(RefreshTokenBearer()),
    db: AsyncSession = Depends(get_db)
):
    """
    ต่ออายุ access token ด้วย refresh token
    
    ต้องใส่ refresh token ใน Authorization header:
    Authorization: Bearer <refresh_token>
    
    Returns:
        - access_token: Access token ใหม่
    """
    
    # ตรวจสอบว่า refresh token หมดอายุหรือยัง
    expiry_timestamp = token_data.get('exp')
    
    if datetime.utcnow() > datetime.fromtimestamp(expiry_timestamp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token has expired"
        )
    
    # ดึง user data จาก token
    user_info = token_data.get('user')
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token data"
        )
    
    # ตรวจสอบว่า user ยังมีอยู่ใน database
    user_id = user_info.get('user_id')
    user = await AuthService.get_user_by_id(db, user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # สร้าง access token ใหม่
    new_token_data = {
        "user_id": user.id,
        "email": user.email,
        "username": user.username,
        "is_admin": user.is_admin
    }
    
    new_access_token = create_access_token(
        user_data=new_token_data,
        expiry=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "access_token": new_access_token,
            "token_type": "bearer"
        }
    )

# ✅ เพิ่ม Logout Endpoint
@router.post("/logout")
async def logout(
    token: str = Depends(oauth2_scheme)
):
    """
    Logout โดยการ revoke access token
    
    ต้องใส่ access token ใน Authorization header:
    Authorization: Bearer <access_token>
    """
    
    # Decode token เพื่อดึง JTI
    token_data = decode_token(token)
    
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    jti = token_data.get('jti')
    
    if not jti:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token data"
        )
    
    # คำนวณเวลาหมดอายุ (เก็บใน Redis จนกว่า token จะหมดอายุจริงๆ)
    exp = token_data.get('exp')
    now = datetime.utcnow().timestamp()
    expiry_seconds = int(exp - now)
    
    # เพิ่ม JTI ลง blocklist
    add_jti_to_blocklist(jti, expiry=expiry_seconds)
    
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "Logged out successfully"
        }
    )