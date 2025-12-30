from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

app = FastAPI(docs_url="/docs", redoc_url=None)

# Madde 5: Token Authentication (Basit haliyle)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    return {"access_token": form_data.username + "123", "token_type": "bearer"}

# Madde 2: REST API - Basit bir veri listesi (Veritabanı niyetine)
# Mevcut ürün listemiz
products = [
    {"id": 1, "name": "Laptop", "price": 15000},
    {"id": 2, "name": "Phone", "price": 10000},
    {"id": 3, "name": "Tablet", "price": 7500},
    {"id": 4, "name": "Mouse", "price": 1000},
    {"id": 5, "name": "KEyboard", "price": 1500}
]

# 1. GET - Tüm ürünleri listeler (Zaten sende var)
@app.get("/products")
async def get_products(token: str = Depends(oauth2_scheme)):
    return products

# 2. POST - Yeni ürün ekler (Zaten sende var)
@app.post("/products")
async def create_product(product: dict, token: str = Depends(oauth2_scheme)):
    products.append(product)
    return {"message": "Ürün başarıyla eklendi", "product": product}

# 3. PUT - Mevcut bir ürünü günceller (YENİ EKLE)
@app.put("/products/{product_id}")
async def update_product(product_id: int, updated_data: dict, token: str = Depends(oauth2_scheme)):
    for product in products:
        if product["id"] == product_id:
            product.update(updated_data)
            return {"message": "Ürün güncellendi", "updated": product}
    raise HTTPException(status_code=404, detail="Ürün bulunamadı")

# 4. DELETE - Bir ürünü siler (YENİ EKLE)
@app.delete("/products/{product_id}")
async def delete_product(product_id: int, token: str = Depends(oauth2_scheme)):
    global products
    products = [p for p in products if p["id"] != product_id]
    return {"message": f"ID'si {product_id} olan ürün silindi"}

import redis

# Redis bağlantısı (Lokalde çalışırken)
cache = redis.Redis(host='localhost', port=6379, db=0)

@app.get("/cache-test")
async def test_cache():
    cache.set("selam", "merhaba dünya")
    return {"cache_datasi": cache.get("selam")}

import asyncio

# Madde 6: Message Queue mantığı (Basitçe simüle ediyoruz)
queue = asyncio.Queue()

@app.post("/log-mesaj")
async def send_to_queue(message: str):
    await queue.put(message)
    return {"durum": "Mesaj kuyruğa eklendi", "mesaj": message}

@app.get("/")
async def root():
    return {"mesaj": "Sistem Tasarımı Projesi Çalışıyor!"} 