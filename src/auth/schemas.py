from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional

# ========== User Schemas ==========
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    """Schema สำหรับ Register"""
    password: str = Field(..., min_length=6, max_length=72)             # ✅ เพิ่ม max_length

    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v: str) -> str:
        """ตรวจสอบว่า password ไม่เกิน 72 bytes"""
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes')
        return v

class UserLogin(BaseModel):
    """Schema สำหรับ Login"""
    email: EmailStr
    password: str = Field(..., max_length=72)                   # ✅ เพิ่ม max_length
    
    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v: str) -> str:
        """ตรวจสอบว่า password ไม่เกิน 72 bytes"""
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes')
        return v

class UserResponse(UserBase):
    """Schema สำหรับ Response"""
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """Schema สำหรับ Token"""
    access_token: str
    token_type: str = "bearer"
    refresh_token: Optional[str] = None  

class TokenData(BaseModel):
    """Schema สำหรับ Token Data"""
    user_id: Optional[int] = None
    username: Optional[str] = None