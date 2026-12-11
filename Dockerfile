 FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends openssl && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY --chown=appuser:appuser *.py ./
COPY --chown=appuser:appuser generate_cert.sh ./

RUN mkdir -p /public-certs && \
    chown appuser:appuser /app /public-certs && \
    chmod 755 /public-certs

USER appuser

EXPOSE 5000 5443

CMD ["sh", "-c", "bash generate_cert.sh && python app.py"]
