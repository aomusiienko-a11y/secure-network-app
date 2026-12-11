import jwt
import os
import logging
import secrets
from datetime import datetime, timedelta, timezone

# Секретний ключ для підпису токенів
SECRET_KEY = os.getenv("JWT_SECRET") or secrets.token_hex(32)

ALGORITHM = "HS256"
TOKEN_LIFETIME = 30

# Створення токена після автентифікації
def create_token(username, role):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_LIFETIME)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    logging.info("Створено токен для: %r", username)

    return token

# Перевірка справжності та терміну дії токена
def verify_token(token):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "require": ["sub", "role", "iat", "exp"]
            }
        )

        return payload

    except jwt.ExpiredSignatureError:
        logging.warning("Термін дії токена закінчився")
        return None

    except jwt.InvalidTokenError:
        logging.warning("Отримано невалідний токен")
        return None
