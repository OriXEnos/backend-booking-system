from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application configuration settings
    อ่านค่าจาก environment variables และ .env file
    """
    
    # Database (Required)
    DATABASE_URL: str
    
    # Application
    APP_TITLE: str = "Book Management API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Security
    SECRET_KEY: str = "default-secret-key-please-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

# ✅ เพิ่มส่วนนี้
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    
# ✅ สร้าง instance ที่จะใช้ทั่วทั้ง app
settings = Settings()