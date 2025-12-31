# 1. Python'un resmi hafif sürümünü kullan
FROM python:3.10-slim

# 2. Çalışma dizinini ayarla
WORKDIR /app

# 3. Gerekli kütüphaneleri yükle
RUN pip install fastapi uvicorn redis python-multipart

# 4. Kodlarımızı bilgisayardan konteynerin içine kopyala
COPY . .

# 5. Uygulamayı başlat
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]