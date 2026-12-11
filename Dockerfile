FROM python:3.12-slim

# Робоча директорія
WORKDIR /app

# Встановлення необхідних бібліотек
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіювання програмних файлів
COPY server.py client.py ./

# Запуск від непривілейованого користувача
RUN useradd --create-home appuser
USER appuser

# Мережевий порт сервера
EXPOSE 5000

# Запуск сервера
CMD ["flask", "--app", "server", "run", "--host=0.0.0.0", "--port=5000"]
