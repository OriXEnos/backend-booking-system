from sqlalchemy import String, Integer, DateTime , func
from sqlalchemy.orm import Mapped , mapped_column
from datetime import datetime
from src.database import Base

class BookModel(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer,primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False , index=True)
    author: Mapped[str] = mapped_column(String(100), nullable=False)
    publisher : Mapped[str] = mapped_column(String(100), nullable=True)
    published_date: Mapped[str] = mapped_column(String(20), nullable=True)
    page_count: Mapped[int] = mapped_column(Integer, nullable=True)
    language: Mapped[str] = mapped_column(String(20), default="English")
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    updated_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=True,
        onupdate=func.now()
    )

    def __repr__(self):
        return f"<Book(id={self.id}, title={self.title}, author={self.author})>"
    