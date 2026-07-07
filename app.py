import time
import uuid
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI()

EMAIL = "23f2004680@ds.study.iitm.ac.in"

START_TIME = time.time()

REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

LOGS = deque(maxlen=1000)


class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        REQUEST_COUNTER.inc()

        request_id = str(uuid.uuid4())

        response = await call_next(request)

        LOGS.append({
            "level": "INFO",
            "ts": time.time(),
            "path": request.url.path,
            "request_id": request_id
        })

        response.headers["X-Request-ID"] = request_id

        return response


app.add_middleware(LoggingMiddleware)


@app.get("/work")
async def work(n: int):

    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/healthz")
async def health():

    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/metrics")
async def metrics():

    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/logs/tail")
async def logs_tail(limit: int = 10):

    return list(LOGS)[-limit:]