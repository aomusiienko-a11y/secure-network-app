import requests
import os

# Адреса сервера
SERVER_URL = os.getenv(
    "SERVER_URL", "http://127.0.0.1:5000"
)

# Надсилання повідомлення
def send_message(message):
    try:
        response = requests.post(
            SERVER_URL + "/api/message",
            json={"message": message},
            timeout=10
        )

        response.raise_for_status()

        print("Код відповіді:", response.status_code)
        print("Відповідь сервера:", response.json())

    except requests.RequestException as error:
        print("Помилка з'єднання:", error)

if __name__ == "__main__":
    send_message("Тестове повідомлення від клієнта")
