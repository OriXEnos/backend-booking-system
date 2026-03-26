from redis import Redis
from src.config import settings

# ✅ สร้าง Redis client
token_blocklist = Redis(
    host='redis',  # ชื่อ service ใน docker-compose
    port=6379,
    db=0,
    decode_responses=True
)


def add_jti_to_blocklist(jti: str, expiry: int = 3600) -> None:
    """
    เพิ่ม JTI ลงใน blocklist
    
    Args:
        jti: JWT ID (unique identifier)
        expiry: เวลาหมดอายุเป็นวินาที (default 1 hour)
    """
    token_blocklist.set(
        name=jti,
        value="",
        ex=expiry
    )


def token_in_blocklist(jti: str) -> bool:
    """
    ตรวจสอบว่า JTI อยู่ใน blocklist หรือไม่
    
    Args:
        jti: JWT ID
    
    Returns:
        True ถ้า token ถูก revoke, False ถ้าไม่
    """
    result = token_blocklist.get(jti)
    return result is not None


def revoke_token(jti: str, expiry: int = 3600) -> None:
    """
    Revoke token โดยเพิ่ม JTI ลง blocklist
    (Alias สำหรับ add_jti_to_blocklist)
    """
    add_jti_to_blocklist(jti, expiry)