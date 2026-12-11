import requests
import os
import getpass
import pyotp

SERVER_URL = os.getenv(
    "SECURE_SERVER_URL",
    "https://127.0.0.1:5443"
)

CERT_PATH = os.getenv(
    "CERT_PATH", "certs/cert.pem"
)

# Автентифікація користувача
def login(username, password, otp=None):
    data = {
        "username": username,
        "password": password
    }

    if otp:
        data["otp"] = otp

    response = requests.post(
        SERVER_URL + "/login",
        json=data,
        verify=CERT_PATH,
        timeout=10
    )

    response.raise_for_status()
    print("Автентифікація успішна")

    return response.json()["token"]

# Надсилання захищеного повідомлення
def send_message(token, message):
    response = requests.post(
        SERVER_URL + "/api/message",
        json={"message": message},
        headers={
            "Authorization": "Bearer " + token
        },
        verify=CERT_PATH,
        timeout=10
    )

    response.raise_for_status()

    print("TLS-сертифікат перевірено")
    print("Код відповіді:", response.status_code)
    print("Відповідь сервера:", response.json())

if __name__ == "__main__":
    username = os.getenv("CLIENT_USERNAME") or input("Логін: ")
    password = os.getenv("CLIENT_PASSWORD") or getpass.getpass("Пароль: ")

    secret = os.getenv("CLIENT_MFA_SECRET")

    if secret:
        otp = pyotp.TOTP(secret).now()
    else:
        otp = input("Код MFA (Enter, якщо немає): ")

    try:
        token = login(username, password, otp)

        send_message(
            token,
            "Захищене повідомлення від клієнта"
        )

    except requests.exceptions.SSLError:
        print("Помилка перевірки TLS-сертифіката")
        raise SystemExit(1)

    except requests.RequestException as error:
        print("Помилка запиту:", error)
        raise SystemExit(1)
