from typing import Optional, List
from fastapi import APIRouter, Header, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.database import get_db
from .models import BookModel
from .schemas import Book, BookCreate, BookUpdateSchema
from .service import BookService 

router = APIRouter()

# ========== Database Endpoints ==========

@router.get('/', response_model=List[Book])
async def get_all_books(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """ดึง books ทั้งหมดจาก database"""
    books = await BookService.get_all_books(db, skip, limit)
    await db.commit()
    return books

@router.get('/{book_id}', response_model=Book)
async def get_book(book_id: int, db: AsyncSession = Depends(get_db)):
    """ดึง book ตาม ID"""
    book = await BookService.get_book_by_id(db, book_id)

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    
    await db.commit()
    return book

@router.post('/', response_model=Book, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate, db: AsyncSession = Depends(get_db)):
    """สร้าง book ใหม่"""
    new_book = await BookService.create_book(db, book)
    await db.commit()
    return new_book

@router.patch('/{book_id}', response_model=Book)
async def update_book(
    book_id: int,
    book_update: BookUpdateSchema,
    db: AsyncSession = Depends(get_db)
):
    """อัปเดต book"""
    # หา book
    updated_book = await BookService.update_book(db, book_id, book_update)
    
    if not updated_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    
    
    # Commit
    await db.commit()
    return updated_book

@router.delete('/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, db: AsyncSession = Depends(get_db)):
    """ลบ book"""
    # หา book
    success = await BookService.delete_book(db, book_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    
    await db.commit()

# ========== Request Headers Example ==========
@router.get('/headers/info')
async def get_all_request_headers(
    user_agent: Optional[str] = Header(None),
    accept_encoding: Optional[str] = Header(None),
    referer: Optional[str] = Header(None),
    connection: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    host: Optional[str] = Header(None),
):
    request_headers = {
        "User-Agent": user_agent,
        "Accept-Encoding": accept_encoding,
        "Referer": referer,
        "Accept-Language": accept_language,
        "Connection": connection,
        "Host": host
    }
    return request_headers