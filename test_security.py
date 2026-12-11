import os
import pytest
import jwt
import pyotp
from datetime import datetime, timedelta, timezone

# Облікові дані лише для тестування
os.environ["ADMIN_PASSWORD"] = "TestAdmin123!"
os.environ["STUDENT_PASSWORD"] = "TestStudent123!"
os.environ["ADMIN_MFA_SECRET"] = pyotp.random_base32()

from app import app
from protection import limiter
from tokens import SECRET_KEY, ALGORITHM
from auth import users

@pytest.fixture
def client():
    app.config["TESTING"] = True
    limiter.reset()

    with app.test_client() as client:
        yield client

def student_token(client):
    response = client.post("/login", json={
        "username": "student",
        "password": "TestStudent123!"
    })

    assert response.status_code == 200
    return response.json["token"]

# Тест доступності сервера
def test_server(client):
    response = client.get("/")
    assert response.status_code == 200

# Тест правильного пароля
def test_valid_login(client):
    assert student_token(client)

# Тест неправильного пароля
def test_invalid_login(client):
    response = client.post("/login", json={
        "username": "student",
        "password": "incorrect"
    })

    assert response.status_code == 401

# Тест хешування пароля
def test_password_hash():
    assert b"TestStudent123!" not in users["student"]["password_hash"]

# Тест запиту без токена
def test_missing_token(client):
    response = client.post("/api/message", json={
        "message": "Test"
    })

    assert response.status_code == 401

# Тест недійсного токена
def test_invalid_token(client):
    response = client.post(
        "/api/message",
        json={"message": "Test"},
        headers={"Authorization": "Bearer invalid"}
    )

    assert response.status_code == 401

# Тест простроченого токена
def test_expired_token(client):
    now = datetime.now(timezone.utc)

    token = jwt.encode({
        "sub": "student",
        "role": "user",
        "iat": now - timedelta(hours=2),
        "exp": now - timedelta(hours=1)
    }, SECRET_KEY, algorithm=ALGORITHM)

    response = client.post(
        "/api/message",
        json={"message": "Test"},
        headers={"Authorization": "Bearer " + token}
    )

    assert response.status_code == 401

# Тест захищеного повідомлення
def test_secure_message(client):
    token = student_token(client)

    response = client.post(
        "/api/message",
        json={"message": "Test message"},
        headers={"Authorization": "Bearer " + token}
    )

    assert response.status_code == 200

# Тест обмеження прав користувача
def test_admin_access_denied(client):
    token = student_token(client)

    response = client.get(
        "/admin",
        headers={"Authorization": "Bearer " + token}
    )

    assert response.status_code == 403

# Тест входу без MFA
def test_missing_mfa(client):
    response = client.post("/login", json={
        "username": "admin",
        "password": "TestAdmin123!"
    })

    assert response.status_code == 401

# Тест входу з MFA
def test_valid_mfa(client):
    secret = os.environ["ADMIN_MFA_SECRET"]
    otp = pyotp.TOTP(secret).now()

    response = client.post("/login", json={
        "username": "admin",
        "password": "TestAdmin123!",
        "otp": otp
    })

    assert response.status_code == 200

    token = response.json["token"]

    response = client.get(
        "/admin",
        headers={"Authorization": "Bearer " + token}
    )

    assert response.status_code == 200

# Тест захисту від перебору паролів
def test_brute_force_protection(client):
    for _ in range(5):
        response = client.post("/login", json={
            "username": "student",
            "password": "incorrect"
        })

        assert response.status_code == 401

    response = client.post("/login", json={
        "username": "student",
        "password": "incorrect"
    })

    assert response.status_code == 429
