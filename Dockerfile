FROM python:3.12-slim

# Робоча директорія
WORKDIR /app

# Встановлення OpenSSL
RUN apt-get update && \
    apt-get install -y --no-install-recommends openssl && \
    rm -rf /var/lib/apt/lists/*

# Встановлення бібліотек Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Створення непривілейованого користувача
RUN useradd --create-home appuser

# Копіювання програмних модулів
COPY --chown=appuser:appuser *.py ./
COPY --chown=appuser:appuser generate_cert.sh ./

# Налаштування прав доступу
RUN chown appuser:appuser /app

USER appuser

# Генерація сертифіката під час запуску
EXPOSE 5000 5443

CMD ["sh", "-c", "bash generate_cert.sh && python app.py"]
