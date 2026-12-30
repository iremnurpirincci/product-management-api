"""JWT ile kimlik doğrulama.

Kullanıcı adı, şifre ve imza anahtarı ortam değişkenlerinden okunur:
APP_USERNAME, APP_PASSWORD, JWT_SECRET (en az 32 karakter).
Biri eksikse uygulama açılmaz; böylece varsayılan bir şifreyle yayına çıkılamaz.
"""
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(minutes=30)


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} ortam değişkeni tanımlı değil (.env.example dosyasına bakın)")
    return value


USERNAME = _required("APP_USERNAME")
PASSWORD = _required("APP_PASSWORD")
JWT_SECRET = _required("JWT_SECRET")
if len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET en az 32 karakter olmalı")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def check_credentials(username: str, password: str) -> bool:
    """İki alanı da sabit sürede karşılaştırır."""
    user_ok = secrets.compare_digest(username.encode(), USERNAME.encode())
    password_ok = secrets.compare_digest(password.encode(), PASSWORD.encode())
    return user_ok and password_ok


def create_token(username: str) -> str:
    expires_at = datetime.now(timezone.utc) + TOKEN_LIFETIME
    return jwt.encode({"sub": username, "exp": expires_at}, JWT_SECRET, algorithm=ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    """İmzası geçersiz veya süresi dolmuş token için 401 döner."""
    try:
        payload = jwt.decode(
            token, JWT_SECRET, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]}
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya süresi dolmuş token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload["sub"]
