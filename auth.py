import bcrypt
import os
import logging

# Сховище облікових записів
users = {}

# Створення облікового запису
def create_user(username, password, role="user"):
    if not username or not isinstance(password, str):
        return False

    if not 8 <= len(password.encode("utf-8")) <= 72:
        return False

    if username in users:
        return False

    if role not in ("user", "admin"):
        return False

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    users[username] = {
        "password_hash": password_hash,
        "role": role
    }

    logging.info("Створено користувача: %r", username)
    return True

# Перевірка облікових даних
def authenticate(username, password):
    if not isinstance(username, str):
        return None

    if not isinstance(password, str):
        return None

    if len(password.encode("utf-8")) > 72:
        return None

    user = users.get(username)

    if user and bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"]
    ):
        logging.info("Успішний вхід: %r", username)

        return {
            "username": username,
            "role": user["role"]
        }

    logging.warning("Невдала спроба входу: %r", username)
    return None

# Перевірка прав доступу
def check_role(user, required_role):
    return bool(user and user.get("role") == required_role)

# Ініціалізація навчальних облікових записів
def init_users():
    accounts = [
        ("admin", "ADMIN_PASSWORD", "admin"),
        ("student", "STUDENT_PASSWORD", "user")
    ]

    for username, variable, role in accounts:
        password = os.getenv(variable)

        if password:
            create_user(username, password, role)
