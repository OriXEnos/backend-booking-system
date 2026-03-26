from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import uuid
import logging

from src.config import settings

# JWT Configuration
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES


def create_access_token(
    user_data: dict,
    expiry: Optional[timedelta] = None,
    refresh: bool = False
) -> str:
    """สร้าง JWT access token"""
    payload = {}
    
    # เพิ่มข้อมูล user
    payload['user'] = user_data
    
    # กำหนดเวลาหมดอายุ
    if expiry is not None:
        expire = datetime.utcnow() + expiry
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    payload['exp'] = expire
    payload['jti'] = str(uuid.uuid4())
    payload['refresh'] = refresh
    
    # Encode เป็น JWT
    try:
        token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
        return token
    except Exception as e:
        logging.exception(f"Error creating access token: {e}")
        raise


def decode_token(token: str) -> Optional[dict]:
    """Decode และ validate JWT token"""
    try:
        token_data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return token_data
    
    except jwt.ExpiredSignatureError:
        logging.warning("Token has expired")
        return None
    
    except jwt.JWTClaimsError:
        logging.warning("Invalid token claims")
        return None
    
    except JWTError as e:
        logging.exception(f"JWT Error: {e}")
        return None


def verify_token(token: str, refresh: bool = False) -> Optional[dict]:
    """ตรวจสอบ token และคืนค่า user data"""
    token_data = decode_token(token)
    
    if token_data is None:
        return None
    
    # ตรวจสอบว่า token type ตรงกันหรือไม่
    if token_data.get('refresh') != refresh:
        logging.warning(f"Token type mismatch. Expected refresh={refresh}")
        return None
    
    return token_data.get('user')


def create_refresh_token(user_data: dict) -> str:
    """สร้าง refresh token (มีอายุ 7 วัน)"""
    expires_delta = timedelta(days=7)
    
    return create_access_token(
        user_data=user_data,
        expiry=expires_delta,
        refresh=True
    )