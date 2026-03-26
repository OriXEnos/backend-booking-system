from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.auth.jwt import verify_token, decode_token         
from src.auth.service import AuthService
from src.auth.models import User

from src.auth.redis_client import token_in_blocklist  


# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """ดึง current user จาก JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Verify token
    user_data = verify_token(token)
    if user_data is None:
        raise credentials_exception
    
    # ✅ Decode เพื่อดึง JTI
    token_data = decode_token(token)
    if token_data is None:
        raise credentials_exception
    
    # ✅ Check blocklist
    jti = token_data.get('jti')
    if jti and token_in_blocklist(jti):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked"
        )

    # ดึง user_id
    user_id = user_data.get("user_id")
    if user_id is None:
        raise credentials_exception
    
    # ดึง user จาก database
    user = await AuthService.get_user_by_id(db, user_id)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """ตรวจสอบว่า user active หรือไม่"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_admin_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """ตรวจสอบว่า user เป็น admin หรือไม่"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Admin access required."
        )
    return current_user

# ✅ เพิ่มส่วนนี้ - RefreshTokenBearer
class RefreshTokenBearer(HTTPBearer):
    """
    Custom HTTPBearer สำหรับ refresh token
    ตรวจสอบว่า token ที่ส่งมาเป็น refresh token และยัง valid
    """
    
    def __init__(self, auto_error: bool = True):
        super(RefreshTokenBearer, self).__init__(auto_error=auto_error)
    
    async def __call__(
        self, 
        request: Request
    ) -> HTTPAuthorizationCredentials | None:
        """
        ตรวจสอบ refresh token จาก Authorization header
        """
        # ดึง credentials จาก header
        creds = await super(RefreshTokenBearer, self).__call__(request)
        
        if creds is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid authorization credentials"
            )
        
        token = creds.credentials
        
        # Decode token
        token_data = decode_token(token)
        
        # ตรวจสอบว่า token valid หรือไม่
        if not self.token_valid(token_data):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or expired token"
            )
        
        # ✅ Check blocklist
        jti = token_data.get('jti')
        if jti and token_in_blocklist(jti):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked"
            )

        # ตรวจสอบว่าเป็น refresh token หรือไม่
        if not self.verify_token_data(token_data):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please provide a valid refresh token"
            )
        
        return token_data
    
    def token_valid(self, token_data: dict | None) -> bool:
        """ตรวจสอบว่า token decode ได้หรือไม่"""
        return token_data is not None
    
    def verify_token_data(self, token_data: dict) -> bool:
        """ตรวจสอบว่าเป็น refresh token หรือไม่"""
        return token_data.get('refresh') is True
