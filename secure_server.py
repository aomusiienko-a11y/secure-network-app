import ssl
import logging
from server import app

# Налаштування журналу подій
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

# Налаштування захищеного з'єднання
def create_ssl_context():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    # Мінімальна дозволена версія TLS
    context.minimum_version = ssl.TLSVersion.TLSv1_2

    # Завантаження сертифіката та приватного ключа
    context.load_cert_chain(
        certfile="certs/cert.pem",
        keyfile="certs/key.pem"
    )

    return context

if __name__ == "__main__":
    logging.info("Запуск захищеного HTTPS-сервера")

    app.run(
        host="127.0.0.1",
        port=5443,
        ssl_context=create_ssl_context(),
        debug=False
    )
