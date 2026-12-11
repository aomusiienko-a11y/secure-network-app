import pyotp
import logging
import threading

# Сховище секретних ключів користувачів
mfa_secrets = {}
last_used = {}
lock = threading.Lock()

# Налаштування другого фактора
def enable_mfa(username):
    with lock:
        if username not in mfa_secrets:
            mfa_secrets[username] = pyotp.random_base32()

        return mfa_secrets[username]

# Перевірка наявності другого фактора
def is_mfa_enabled(username):
    return username in mfa_secrets

# Формування адреси для Authenticator
def get_provisioning_uri(username):
    secret = mfa_secrets.get(username)

    if not secret:
        return None

    return pyotp.TOTP(secret).provisioning_uri(
        name=username,
        issuer_name="Secure Network App"
    )

# Перевірка одноразового пароля
def verify_otp(username, code):
    if not isinstance(code, str):
        return False

    if len(code) != 6 or not code.isascii() or not code.isdigit():
        return False

    with lock:
        secret = mfa_secrets.get(username)

        if not secret:
            return False

        totp = pyotp.TOTP(secret)
        current_time = totp.timecode(
            __import__("datetime").datetime.now()
        )

        if totp.verify(code, valid_window=0):
            if last_used.get(username, -1) >= current_time:
                return False

            last_used[username] = current_time

            logging.info(
                "Успішна MFA-перевірка: %r", username
            )
            return True

        logging.warning(
            "Невірний одноразовий пароль: %r", username
        )
        return False
