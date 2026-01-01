import os
import redis
import asyncio
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional

# Uygulama Başlatma
app = FastAPI(
    title="Yazılım Sistem Tasarımı Final Projesi",
    description="Güvenli Ürün Yönetim Sistemi - REST API, Auth ve Caching",
    version="2.0.0",
    docs_url="/docs"
)

# --- 1. GÜVENLİK YAPILANDIRMASI (OAuth2) ---
# Swagger üzerinden 'Authorize' dediğinde token buradaki logic ile çalışır.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- 2. VERİ MODELLEME (Pydantic) ---
# Bu sınıflar, API'ye gelen verinin tipini ve doğruluğunu kontrol eder.
class Product(BaseModel):
    id: int
    name: str
    price: float

# --- 3. REDIS BAĞLANTISI (Hata Toleranslı) ---
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
try:
    cache = redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)
except Exception:
    cache = None

# --- 4. TOKEN ALMA (Giriş Yapma) ---
@app.post("/token", tags=["Güvenlik"])
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Kullanıcı adı ve şifre alır. 
    İsteğin üzerine: Kullanıcı isminin sonuna '123' ekleyerek bir token üretir.
    """
    token_olustur = f"{form_data.username}123"
    return {"access_token": token_olustur, "token_type": "bearer"}

# --- 5. VERİ TABANI SİMÜLASYONU (Başlangıç Verileri) ---
products_db = [
    {"id": 1, "name": "Laptop", "price": 15000.0},
    {"id": 2, "name": "Phone", "price": 10000.0},
    {"id": 3, "name": "Tablet", "price": 7500.0},
    {"id": 4, "name": "Monitor", "price": 4500.0},
    {"id": 5, "name": "Keyboard", "price": 1200.0}
]

# --- 6. REST API ENDPOINTLERİ (Korumalı CRUD İşlemleri) ---

# [GET] Tüm Ürünleri Listele
@app.get("/products", response_model=List[Product], tags=["Ürün Yönetimi"])
async def get_products(token: str = Depends(oauth2_scheme)):
    """Tüm ürünleri listeler. Token gereklidir."""
    return products_db

# [POST] Yeni Ürün Ekle
@app.post("/products", status_code=status.HTTP_201_CREATED, tags=["Ürün Yönetimi"])
async def create_product(product: Product, token: str = Depends(oauth2_scheme)):
    """Sisteme yeni bir ürün kaydeder. Token gereklidir."""
    products_db.append(product.dict())
    return {"message": "Ürün başarıyla eklendi", "product": product}

# [PUT] Ürün Güncelle (Eksiksiz Versiyon)
@app.put("/products/{product_id}", tags=["Ürün Yönetimi"])
async def update_product(product_id: int, updated_product: Product, token: str = Depends(oauth2_scheme)):
    """ID'si verilen ürünün bilgilerini günceller. Token gereklidir."""
    for index, product in enumerate(products_db):
        if product["id"] == product_id:
            products_db[index] = updated_product.dict()
            return {"message": f"ID:{product_id} güncellendi", "new_data": updated_product}
    raise HTTPException(status_code=404, detail="Ürün bulunamadı")

# [DELETE] Ürün Sil
@app.delete("/products/{product_id}", tags=["Ürün Yönetimi"])
async def delete_product(product_id: int, token: str = Depends(oauth2_scheme)):
    """ID'si verilen ürünü sistemden kaldırır. Token gereklidir."""
    global products_db
    original_count = len(products_db)
    products_db = [p for p in products_db if p["id"] != product_id]
    
    if len(products_db) < original_count:
        return {"message": f"ID:{product_id} başarıyla silindi"}
    raise HTTPException(status_code=404, detail="Ürün bulunamadı")

# --- 7. SİSTEM TESTLERİ (Redis Caching) ---

@app.get("/cache-test", tags=["Sistem Testleri"])
async def test_cache(token: str = Depends(oauth2_scheme)):
    """Redis bağlantısını test eder. Token gereklidir."""
    if not cache:
        return {"hata": "Redis bağlı değil (Mimari hazır, servis bekleniyor)"}
    try:
        cache.set("sunum_durumu", "Basarili", ex=60)
        return {"durum": "Redis Calisiyor", "veri": cache.get("sunum_durumu")}
    except Exception as e:
        return {"hata": "Baglanti koptu", "detay": str(e)}

# --- 8. ANA SAYFA ---

@app.get("/", tags=["Genel"])
async def root():
    return {
        "mesaj": "Sistem Tasarımı API Canlıda!",
        "ipucu": "İşlem yapmak için /docs adresinden giriş (Authorize) yapmalısınız."
    }