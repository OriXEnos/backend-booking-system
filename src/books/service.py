from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from .models import BookModel
from .schemas import BookCreate, BookUpdateSchema


class BookService:
    """
    Service class สำหรับจัดการ CRUD operations ของ Books
    แยก business logic ออกจาก API routes
    """
    
    @staticmethod
    async def get_all_books(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[BookModel]:
        """ดึง books ทั้งหมด"""
        result = await db.execute(
            select(BookModel).offset(skip).limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def get_book_by_id(
        db: AsyncSession,
        book_id: int
    ) -> Optional[BookModel]:
        """ดึง book ตาม ID"""
        result = await db.execute(
            select(BookModel).where(BookModel.id == book_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_book(
        db: AsyncSession,
        book: BookCreate
    ) -> BookModel:
        """สร้าง book ใหม่"""
        db_book = BookModel(**book.model_dump())
        db.add(db_book)
        await db.flush()
        await db.refresh(db_book)
        return db_book
    
    @staticmethod
    async def update_book(
        db: AsyncSession,
        book_id: int,
        book_update: BookUpdateSchema
    ) -> Optional[BookModel]:
        """อัปเดต book"""
        db_book = await BookService.get_book_by_id(db, book_id)
        
        if not db_book:
            return None
        
        # อัปเดตเฉพาะ fields ที่ส่งมา
        update_data = book_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_book, key, value)
        
        await db.flush()
        await db.refresh(db_book)
        return db_book
    
    @staticmethod
    async def delete_book(
        db: AsyncSession,
        book_id: int
    ) -> bool:
        """ลบ book"""
        db_book = await BookService.get_book_by_id(db, book_id)
        
        if not db_book:
            return False
        
        await db.delete(db_book)
        return True