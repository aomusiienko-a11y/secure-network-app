import logging
import os
from functools import wraps
from flask import Flask, request, jsonify

from auth import authenticate, init_users
from tokens import create_token, verify_token
from protection import init_protection, login_limit
from mfa import enable_mfa, is_mfa_enabled, verify_otp
from secure_server import create_ssl_context

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16384

# Налаштування журналу подій
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("security.log")
    ],
    force=True
)

init_users()
init_protection(app)

# Налаштування MFA для адміністратора
if os.getenv("ADMIN_MFA_SECRET"):
    from mfa import mfa_secrets
    mfa_secrets["admin"] = os.environ["ADMIN_MFA_SECRET"]

# Перевірка токена та прав доступу
def require_token(role=None):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")

            if not header.startswith("Bearer "):
                return jsonify({"error": "Токен відсутній"}), 401

            user = verify_token(header[7:])

            if not user:
                return jsonify({"error": "Недійсний токен"}), 401

            if role and user.get("role") != role:
                logging.warning(
                    "Відмовлено в доступі: %r", user["sub"]
                )
                return jsonify({"error": "Недостатньо прав"}), 403

            return function(user, *args, **kwargs)

        return wrapper
    return decorator

# Реєстрація запитів
@app.after_request
def log_request(response):
    logging.info(
        "IP=%s method=%s path=%r status=%s",
        request.remote_addr,
        request.method,
        request.path,
        response.status_code
    )
    return response

# Головна сторінка
@app.route("/")
def home():
    return jsonify({
        "message": "Захищений мережевий застосунок",
        "status": "active",
        "authentication": "JWT",
        "mfa": "TOTP"
    })

# Вхід користувача
@app.route("/login", methods=["POST"])
@login_limit
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Некоректні дані"}), 400

    username = data.get("username")
    password = data.get("password")

    user = authenticate(username, password)

    if not user:
        return jsonify({"error": "Невірні облікові дані"}), 401

    if is_mfa_enabled(username):
        if not verify_otp(username, data.get("otp")):
            return jsonify({
                "error": "Потрібен дійсний одноразовий код"
            }), 401

    token = create_token(username, user["role"])

    return jsonify({
        "token": token,
        "role": user["role"],
        "expires_in": 1800
    })

# Захищений обмін повідомленнями
@app.route("/api/message", methods=["POST"])
@require_token()
def message(user):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Некоректні дані"}), 400

    text = data.get("message")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Повідомлення відсутнє"}), 400

    logging.info("Повідомлення від: %r", user["sub"])

    return jsonify({
        "status": "success",
        "user": user["sub"],
        "message": text
    })

# Ресурс лише для адміністратора
@app.route("/admin")
@require_token("admin")
def admin(user):
    return jsonify({
        "message": "Панель адміністратора",
        "user": user["sub"]
    })

# Запуск захищеного сервера
if __name__ == "__main__":
    app.run(
        host=os.getenv("SERVER_HOST", "127.0.0.1"),
        port=5443,
        ssl_context=create_ssl_context(),
        debug=False
    )
