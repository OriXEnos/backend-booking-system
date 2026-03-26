from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.books.routes import router as book_router
from src.database import engine, Base
from src.auth.routes import router as auth_router
from src.config import settings

# ✅ Lifespan สำหรับสร้าง tables อัตโนมัติ
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: สร้าง tables
    # print("🚀 Creating database tables...")
    # async with engine.begin() as conn:
    #   await conn.run_sync(Base.metadata.create_all)
    print("✅ Application startup !")
    
    yield
    
    # Shutdown
    print("👋 Shutting down...")

# ✅ สร้าง FastAPI app
app = FastAPI(
    title= settings.APP_TITLE,
    description="API for managing books with PostgreSQL + pgAdmin",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

# ✅ Include router
app.include_router(
    book_router,
    prefix="/api/v1/books",
    tags=["Books"]
)

# ✅ Auth Router
app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to Book Management API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "database": "PostgreSQL",
        "admin": "pgAdmin at http://localhost:5050"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "database": "PostgreSQL connected",
        "debug": settings.DEBUG
    }