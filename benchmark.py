import requests
import time
import statistics
import json
import os

HTTP_URL = os.getenv(
    "SERVER_URL",
    "http://172.28.0.11:5000"
)

HTTPS_URL = os.getenv(
    "SECURE_SERVER_URL",
    "https://172.28.0.10:5443"
)

CERT_PATH = os.getenv(
    "CERT_PATH",
    "/public-certs/cert.pem"
)

REQUEST_COUNT = 30

# Вимірювання часу виконання запитів
def benchmark(url, cert=True):
    times = []

    for _ in range(REQUEST_COUNT):
        start = time.perf_counter()

        response = requests.get(
            url + "/",
            verify=cert,
            timeout=10
        )

        response.raise_for_status()

        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)

    return {
        "requests": len(times),
        "average_ms": round(statistics.mean(times), 3),
        "median_ms": round(statistics.median(times), 3),
        "minimum_ms": round(min(times), 3),
        "maximum_ms": round(max(times), 3),
        "total_ms": round(sum(times), 3)
    }

if __name__ == "__main__":
    print("Тестування HTTP...")
    http = benchmark(HTTP_URL)

    print("Тестування HTTPS...")
    https = benchmark(HTTPS_URL, CERT_PATH)

    difference = (
        (https["average_ms"] - http["average_ms"])
        / http["average_ms"] * 100
    )

    results = {
        "HTTP": http,
        "HTTPS": https,
        "difference_percent": round(difference, 2)
    }

    print(json.dumps(
        results,
        indent=4,
        ensure_ascii=False
    ))

    with open(
        "benchmark_results.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Результати збережено")
