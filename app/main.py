import os
import time
import random
import threading
import requests
from fastapi import FastAPI, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI()

REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["path", "method", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["path"])

STATE = {
    "latency_ms": 0,
    "fail_rate": 0.0,          # 0.0 to 1.0
    "dep_timeout": False,      # simulate dependency timeout
}

DEPENDENCY_URL = os.getenv("DEPENDENCY_URL", "https://httpbin.org/delay/2")


def record(path: str, method: str, status: str, duration: float):
    REQUESTS.labels(path=path, method=method, status=status).inc()
    LATENCY.labels(path=path).observe(duration)


@app.get("/health")
def health():
    start = time.time()
    record("/health", "GET", "200", time.time() - start)
    return {"status": "ok"}


@app.get("/orders")
def orders():
    start = time.time()

    # Latency spike
    if STATE["latency_ms"] > 0:
        time.sleep(STATE["latency_ms"] / 1000.0)

    # 5xx burst
    if STATE["fail_rate"] > 0 and random.random() < STATE["fail_rate"]:
        duration = time.time() - start
        record("/orders", "GET", "500", duration)
        return Response(content="simulated failure", status_code=500)

    #  Dependency timeout
    if STATE["dep_timeout"]:
        try:
            # force a client side timeout
            requests.get(DEPENDENCY_URL, timeout=0.2)
        except Exception:
            duration = time.time() - start
            record("/orders", "GET", "504", duration)
            return Response(content="simulated dependency timeout", status_code=504)

    duration = time.time() - start
    record("/orders", "GET", "200", duration)
    return {"orders": [{"id": 1, "item": "coffee"}]}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/chaos")
def chaos(latency_ms: int = 0, fail_rate: float = 0.0, dep_timeout: bool = False):
    STATE["latency_ms"] = max(0, latency_ms)
    STATE["fail_rate"] = min(max(fail_rate, 0.0), 1.0)
    STATE["dep_timeout"] = bool(dep_timeout)
    return {"state": STATE}
