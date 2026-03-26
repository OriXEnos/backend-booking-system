from pydantic import BaseModel , Field
from typing import Optional
from datetime import datetime

class Header(BaseModel):
    user_agent: str
    accept_encoding: str
    referer : str
    connection: str
    accept_language: str
    host: str

# ========== Book Schemas ==========
class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    publisher: Optional[str] = None
    published_date: Optional[str] = None
    page_count: Optional[int] = Field(None, gt=0)
    language: str = Field(default="English", max_length=20)

class BookCreate(BookBase):
    """Schema สำหรับสร้าง Book ใหม่"""
    pass

class BookUpdateSchema(BaseModel):
    """Schema สำหรับ Update Book"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    publisher: Optional[str] = None
    page_count: Optional[int] = Field(None, gt=0)
    language: Optional[str] = None

class Book(BaseModel):
    """Schema สำหรับ Response"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
