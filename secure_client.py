import requests
import os

# Адреса захищеного сервера
SERVER_URL = os.getenv(
    "SECURE_SERVER_URL",
    "https://127.0.0.1:5443"
)

# Сертифікат для перевірки сервера
CERT_PATH = os.getenv(
    "CERT_PATH", "certs/cert.pem"
)

def send_secure_message(message):
    try:
        response = requests.post(
            SERVER_URL + "/api/message",
            json={"message": message},
            verify=CERT_PATH,
            timeout=10
        )

        response.raise_for_status()

        print("Захищене з'єднання встановлено")
        print("Сертифікат перевірено")
        print("Код відповіді:", response.status_code)
        print("Відповідь сервера:", response.json())

        return True

    except requests.exceptions.SSLError:
        print("Помилка перевірки TLS-сертифіката")
        return False

    except requests.RequestException as error:
        print("Помилка з'єднання:", error)
        return False

if __name__ == "__main__":
    result = send_secure_message(
        "Захищене тестове повідомлення"
    )

    if not result:
        raise SystemExit(1)
