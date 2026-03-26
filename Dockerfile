# เลือก Base Image เป็น Python 3.12 แบบ Slim (ตัวเล็ก ไม่เปลืองทรัพยากร)
FROM python:3.12-slim

# ตั้งค่า Environment Variables
# ป้องกัน Python สร้างไฟล์ .pyc(ไฟล์ขยะ) ที่ไม่จำเป็น
ENV PYTHONDONTWRITEBYTECODE=1

# ให้ Python แสดง Log ออกมาทันที ไม่ต้องรอ Buffer (ช่วยในการ Debug)
ENV PYTHONUNBUFFERED=1

# กำหนด Folder ที่จะทำงานใน Docker เป็น /app
WORKDIR /app

# คัดลอกไฟล์ requirements.txt เข้าไปใน Docker เพื่อติดตั้ง libraries
#(ทำแบบนี้ จะช่วยให้ Docker ใช้ Cache ได้ดีขึ้น ถ้า requirements.txt ไม่เปลี่ยน)
COPY requirements.txt .

# ติดตั้ง Dependencies ที่ระบุใน requirements.txt
# --no cache-dir เพื่อไม่ให้เก็บ Cache ที่ไม่จำเป็น
RUN pip install --no-cache-dir -r requirements.txt

# Copy โค้ดทั้งหมดจากเครื่องเรา เข้าไปใน Docker
COPY . .

# เปิดพอร์ต 8000 เพื่อให้บริการแอปพลิเคชัน
EXPOSE 8000

# คำสั่งรัน Server ด้วย Uvicorn (มาตรฐานนิยมสำหรับ FastAPI)
CMD ["uvicorn","src:app","--host","0.0.0.0","--port","8000"]
