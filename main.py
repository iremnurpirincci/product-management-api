import os
import redis
import asyncio
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional

# Uygulama Yapılandırması
app = FastAPI(
    title="Güvenli Ürün Yönetim Sistemi",
    description="JWT Tabanlı Kimlik Doğrulama ve Bulut Mimarisi Projesi",
    version="1.2.0",
    docs_url="/docs"
)

# --- 1. GÜVENLİK (TOKEN MEKANİZMASI) ---
# tokenUrl="token" ifadesi, Swagger arayüzüne anahtarın nereden alınacağını söyler.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- 2. VERİ MODELLEME ---
class Product(BaseModel):
    id: int
    name: str
    price: float

# --- 3. REDIS BAĞLANTISI ---
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
try:
    cache = redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)
except Exception:
    cache = None

# --- 4. GİRİŞ VE TOKEN ALMA (AUTH) ---
@app.post("/token", tags=["Güvenlik"])
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Kullanıcı buraya kullanıcı adı ve şifre gönderir.
    Sistem ona özel bir 'Access Token' (Giriş Kartı) verir.
    """
    # Sunumda kolaylık için her kullanıcıyı kabul ediyoruz.
    return {"access_token": f"{form_data.username}_secret_key", "token_type": "bearer"}

# --- 5. VERİ TABANI ---
products_db = [
    {"id": 1, "name": "Laptop", "price": 15000.0},
    {"id": 2, "name": "Phone", "price": 10000.0}
]

# --- 6. KORUMALI ENDPOINTLER (Her birinde token zorunlu!) ---

@app.get("/products", response_model=List[Product], tags=["Ürün İşlemleri"])
async def get_products(token: str = Depends(oauth2_scheme)):
    """Sadece token'ı olanlar ürünleri listeleyebilir."""
    return products_db

@app.post("/products", status_code=status.HTTP_201_CREATED, tags=["Ürün İşlemleri"])
async def create_product(product: Product, token: str = Depends(oauth2_scheme)):
    """Sadece token'ı olanlar yeni ürün ekleyebilir."""
    products_db.append(product.dict())
    return {"message": "Başarıyla eklendi", "product": product}

@app.delete("/products/{product_id}", tags=["Ürün İşlemleri"])
async def delete_product(product_id: int, token: str = Depends(oauth2_scheme)):
    """Sadece token'ı olanlar ürün silebilir."""
    global products_db
    products_db = [p for p in products_db if p["id"] != product_id]
    return {"message": "Ürün silindi"}

@app.get("/cache-test", tags=["Sistem"])
async def test_cache(token: str = Depends(oauth2_scheme)):
    """Sadece token'ı olanlar cache testi yapabilir."""
    if not cache: return {"hata": "Redis aktif değil"}
    cache.set("test", "Basarili")
    return {"cache": cache.get("test")}

# --- 7. GENEL ERİŞİM ---
@app.get("/", tags=["Genel"])
async def root():
    return {"mesaj": "Sistem Aktif. İşlem yapmak için lütfen giriş yapın."}