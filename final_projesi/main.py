import os
import asyncio
import redis
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

app = FastAPI(docs_url="/docs", redoc_url=None)

# Redis Bağlantısı (Hataların çözümü burada)
redis_url = os.getenv("REDIS_URL", "redis://redis:6379")
cache = redis.from_url(redis_url, decode_responses=True)

# Madde 5: Token Authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class Product(BaseModel):
    id: int
    name: str
    price: int

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    return {"access_token": form_data.username + "123", "token_type": "bearer"}

products = [
    {"id": 1, "name": "Laptop", "price": 15000},
    {"id": 2, "name": "Phone", "price": 10000},
    {"id": 3, "name": "Tablet", "price": 7500}
]

@app.get("/products")
async def get_products(token: str = Depends(oauth2_scheme)):
    return products

@app.post("/products")
async def create_product(product: Product, token: str = Depends(oauth2_scheme)):
    products.append(product.dict())
    return {"message": "Ürün başarıyla eklendi", "product": product}

@app.put("/products/{product_id}")
async def update_product(product_id: int, updated_data: Product, token: str = Depends(oauth2_scheme)):
    for product in products:
        if product["id"] == product_id:
            product.update(updated_data.dict())
            return {"message": "Ürün güncellendi", "updated": product}
    raise HTTPException(status_code=404, detail="Ürün bulunamadı")

@app.delete("/products/{product_id}")
async def delete_product(product_id: int, token: str = Depends(oauth2_scheme)):
    global products
    products = [p for p in products if p["id"] != product_id]
    return {"message": f"ID'si {product_id} olan ürün silindi"}

@app.get("/cache-test")
async def test_cache():
    try:
        cache.set("selam", "merhaba dünya")
        val = cache.get("selam")
        return {"cache_datasi": val}
    except Exception as e:
        return {"hata": "Redis baglantisi saglanamadi", "detay": str(e)}

@app.get("/")
async def root():
    return {"mesaj": "Sistem Tasarımı Projesi Çalışıyor!"}