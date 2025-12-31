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
    description="Ürün Yönetim Sistemi - REST API, Auth, Caching ve Cloud Dağıtımı",
    version="1.0.0",
    docs_url="/docs", 
    redoc_url=None
)

# --- 1. VERİ MODELLEME (Pydantic) ---
class Product(BaseModel):
    id: int
    name: str
    price: float

# --- 2. REDIS BAĞLANTISI (Dinamik ve Hata Toleranslı) ---
# Render üzerindeki REDIS_URL'i okur, yoksa lokal ağdaki 'redis' hostuna bakar.
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")

try:
    cache = redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)
except Exception:
    cache = None

# --- 3. GÜVENLİK (OAuth2 & JWT Simülasyonu) ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token", tags=["Güvenlik"])
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Basitlik açısından kullanıcı adı + 123 şeklinde token döner
    return {"access_token": f"{form_data.username}123", "token_type": "bearer"}

# --- 4. VERİ TABANI SİMÜLASYONU ---
products_db = [
    {"id": 1, "name": "Laptop", "price": 15000.0},
    {"id": 2, "name": "Phone", "price": 10000.0},
    {"id": 3, "name": "Tablet", "price": 7500.0}
]

# --- 5. REST API ENDPOINTLERİ (CRUD) ---

@app.get("/products", response_model=List[Product], tags=["Ürün Yönetimi"])
async def get_products(token: str = Depends(oauth2_scheme)):
    """Tüm ürünleri listeler. (Auth Gerekli)"""
    return products_db

@app.post("/products", status_code=status.HTTP_201_CREATED, tags=["Ürün Yönetimi"])
async def create_product(product: Product, token: str = Depends(oauth2_scheme)):
    """Yeni bir ürün ekler. (Auth Gerekli)"""
    products_db.append(product.dict())
    return {"message": "Ürün başarıyla eklendi", "product": product}

@app.put("/products/{product_id}", tags=["Ürün Yönetimi"])
async def update_product(product_id: int, updated_product: Product, token: str = Depends(oauth2_scheme)):
    """Mevcut bir ürünü günceller. (Auth Gerekli)"""
    for index, product in enumerate(products_db):
        if product["id"] == product_id:
            products_db[index] = updated_product.dict()
            return {"message": "Ürün güncellendi", "updated": updated_product}
    raise HTTPException(status_code=404, detail="Ürün bulunamadı")

@app.delete("/products/{product_id}", tags=["Ürün Yönetimi"])
async def delete_product(product_id: int, token: str = Depends(oauth2_scheme)):
    """Bir ürünü siler. (Auth Gerekli)"""
    global products_db
    products_db = [p for p in products_db if p["id"] != product_id]
    return {"message": f"ID'si {product_id} olan ürün silindi"}

# --- 6. CACHING & MESSAGE QUEUE TEST ---

@app.get("/cache-test", tags=["Sistem Testleri"])
async def test_cache():
    """Redis bağlantısını ve caching mekanizmasını test eder."""
    if not cache:
        return {"hata": "Redis baglantisi mimari olarak hazir ancak servis su an aktif degil."}
    try:
        cache.set("proje_durum", "Calisiyor", ex=60)
        deger = cache.get("proje_durum")
        return {"durum": "Basarili", "cache_verisi": deger}
    except Exception as e:
        return {"hata": "Baglanti hatasi", "detay": str(e)}

# --- 7. ANA SAYFA ---

@app.get("/", tags=["Genel"])
async def root():
    return {
        "mesaj": "Sistem Tasarımı Projesi Canlıda!",
        "durum": "Aktif",
        "mimari": "FastAPI + Docker + Kubernetes + Cloud"
    }