#!/bin/bash
set -eu

# Створення директорії для сертифікатів
mkdir -p certs
umask 077

# Генерація самопідписаного сертифіката
openssl req -x509 -newkey rsa:2048 \
    -sha256 -days 365 -nodes \
    -keyout certs/key.pem \
    -out certs/cert.pem \
    -subj "/CN=secure-server" \
    -addext "subjectAltName=DNS:secure-server,DNS:localhost,IP:127.0.0.1,IP:172.28.0.10"

chmod 644 certs/cert.pem

echo "TLS-сертифікат успішно створено"
