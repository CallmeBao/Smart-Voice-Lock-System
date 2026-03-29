# Sử dụng Python 3.9 slim để tối ưu dung lượng
FROM python:3.9-slim

# Cài đặt ffmpeg cho thư viện xử lý âm thanh pydub
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements và cài đặt trước để tận dụng Docker Cache
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn backend và utils vào container
COPY ./backend /app/backend
COPY ./utils /app/utils

# Khai báo port hoạt động
EXPOSE 8000

# Lệnh khởi chạy server
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]