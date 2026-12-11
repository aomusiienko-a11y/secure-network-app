import logging
from flask import jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Обмеження кількості запитів
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Налаштування захисту сервера
def init_protection(app):
    limiter.init_app(app)

    @app.errorhandler(429)
    def rate_limit_error(error):
        logging.warning(
            "Перевищено дозволену кількість запитів"
        )

        return jsonify({
            "error": "Забагато запитів",
            "message": "Спробуйте пізніше"
        }), 429

# Обмеження спроб входу
def login_limit(function):
    return limiter.limit("5 per minute")(function)
