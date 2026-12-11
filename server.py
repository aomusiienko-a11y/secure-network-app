from flask import Flask, request, jsonify
import logging

app = Flask(__name__)

# Налаштування журналу подій
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

# Головна сторінка сервера
@app.route("/")
def home():
    return jsonify({
        "message": "Сервер працює"
    })

# Обмін даними між клієнтом і сервером
@app.route("/api/message", methods=["POST"])
def receive_message():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Некоректні дані"}), 400

    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Відсутнє повідомлення"}), 400

    logging.info("Отримано запит від клієнта")

    return jsonify({
        "status": "success",
        "message": message
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
