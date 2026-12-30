# Product Management API

FastAPI ile yazılmış, JWT ile korunan bir ürün yönetimi REST API'si. Ürün ekleme, listeleme, güncelleme ve silme işlemlerini sunar; Docker ile paketlenir ve Kubernetes'e dağıtım tanımı içerir. Yazılım Sistem Tasarımı dersinin final projesi olarak geliştirildi.

![API dokümantasyon ekranı](docs/screenshots/swagger-ui.png)

## Teknolojiler

- Python 3.10+, FastAPI, Pydantic
- PyJWT ile kimlik doğrulama (HS256, 30 dakika geçerli token)
- Redis (bağlantı testi)
- Docker, Docker Compose, Kubernetes
- pytest

## Proje yapısı

```
app/
  main.py              API uç noktaları ve veri modeli
  auth.py              Giriş kontrolü, token üretimi ve doğrulaması
.github/workflows/     Her değişiklikte çalışan testler
tests/                 API ve kimlik doğrulama testleri
k8s/deployment.yaml    Kubernetes Deployment ve Service tanımı
docs/screenshots/      Ekran görüntüleri
Dockerfile
docker-compose.yml     API ve Redis'i birlikte çalıştırır
.env.example           Gerekli ortam değişkenleri
```

## Kurulum

`.env.example` dosyasını `.env` adıyla kopyalayıp `APP_USERNAME`, `APP_PASSWORD` ve `JWT_SECRET` değerlerini doldurun. Biri eksikse uygulama açılmaz. İmza anahtarı üretmek için:

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

### Docker Compose ile

```bash
docker compose up --build
```

### Docker olmadan

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --env-file .env
```

`--env-file` için `python-dotenv` gerekir ve `requirements.txt` içindedir. Redis çalışmıyorsa yalnızca `/cache-test` hata mesajı döner, diğer uç noktalar etkilenmez.

API `http://localhost:8000`, etkileşimli dokümantasyon `http://localhost:8000/docs` adresinde açılır.

## Kullanım

```bash
curl -X POST http://localhost:8000/token -d "username=KULLANICI" -d "password=SIFRE"
curl http://localhost:8000/products -H "Authorization: Bearer TOKEN"
```

| Uç nokta | Açıklama | Token |
|---|---|---|
| `POST /token` | Giriş yapar, JWT döner | Hayır |
| `GET /products` | Ürünleri listeler | Evet |
| `POST /products` | Ürün ekler | Evet |
| `PUT /products/{id}` | Ürünü günceller | Evet |
| `DELETE /products/{id}` | Ürünü siler | Evet |
| `GET /cache-test` | Redis bağlantısını dener | Evet |

## Testler

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Kubernetes

```bash
docker build -t urun-api:latest .
kubectl create secret generic urun-api-secret --from-literal=APP_USERNAME=KULLANICI --from-literal=APP_PASSWORD=SIFRE --from-literal=JWT_SECRET=ANAHTAR
kubectl apply -f k8s/deployment.yaml
```

`imagePullPolicy: Never` ayarı yerel imajı kullanır; imajın kümenin gördüğü Docker ortamında derlenmesi gerekir.

## Bilinen sınırlar

- Ürünler bellekte tutulur: uygulama yeniden başlayınca başlangıç verilerine döner. Kubernetes'teki üç kopya da verisini paylaşmaz, bu yüzden yazma işlemleri kopyalar arasında tutarlı değildir. Kalıcı kullanım için ortak bir veritabanı gerekir.
- Redis yalnızca bağlantı testinde kullanılır, ürün listesi önbelleğe alınmaz. Kubernetes tanımında Redis servisi yoktur.
- Tek kullanıcı vardır; rol ve kayıt sistemi bulunmaz.

## Lisans

[MIT](LICENSE)
