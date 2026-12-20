"""Структуровані логи і лічильники запитів.

Один запит це один рядок JSON у stdout: час у UTC з поясом, рівень, подія,
request_id, метод, шлях, код і тривалість. Ті самі запити рахують лічильники
в пам'яті процесу, їх віддає GET /metrics. Після перезапуску лічильники
починаються з нуля.
"""

import json
import logging
import sys
import time
import uuid
from collections import Counter, deque
from datetime import datetime, timezone
from threading import Lock

from fastapi import FastAPI, Request
from fastapi.responses import Response

LOGGER_NAME = "app"
DURATION_WINDOW = 10_000


class JsonFormatter(logging.Formatter):
    """Пише запис як один рядок JSON з полями з extra={"fields": {...}}."""

    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        line.update(getattr(record, "fields", {}))
        return json.dumps(line, ensure_ascii=False)


def setup_logging() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


log = setup_logging()


def event(name: str, level: int = logging.INFO, **fields) -> None:
    """Подія застосунку: service.start, item.created тощо."""
    log.log(level, name, extra={"fields": fields})


def level_for(status: int) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


class Metrics:
    """Лічильники в пам'яті процесу. Рахують кожен запит, незалежно від коду."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self.requests_total = 0
            self.errors_total = 0
            self.status_codes: Counter[int] = Counter()
            self.durations: deque[float] = deque(maxlen=DURATION_WINDOW)

    def observe(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            self.status_codes[status] += 1
            self.durations.append(duration_ms)

    def p95(self) -> float:
        """Значення, нижче за яке лягли 95% запитів (метод найближчого рангу)."""
        values = sorted(self.durations)
        if not values:
            return 0.0
        rank = max(1, -(-95 * len(values) // 100))
        return round(values[rank - 1], 2)

    def snapshot(self) -> dict:
        with self._lock:
            codes = {str(code): count for code, count in sorted(self.status_codes.items())}
            total, errors = self.requests_total, self.errors_total
        return {
            "requests_total": total,
            "errors_total": errors,
            "status_codes": codes,
            "duration_ms_p95": self.p95(),
        }


metrics = Metrics()


def install(app: FastAPI) -> None:
    """Підключає middleware логування і лічильників до застосунку."""

    @app.middleware("http")
    async def log_requests(request: Request, call_next) -> Response:
        request_id = uuid.uuid4().hex[:8]
        started = time.perf_counter()
        fields = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
        }
        try:
            response = await call_next(request)
        except Exception as error:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            metrics.observe(500, duration_ms)
            event(
                "request",
                logging.ERROR,
                **fields,
                status=500,
                duration_ms=duration_ms,
                error=type(error).__name__,
            )
            raise
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.observe(response.status_code, duration_ms)
        event(
            "request",
            level_for(response.status_code),
            **fields,
            status=response.status_code,
            duration_ms=duration_ms,
        )
        response.headers["X-Request-ID"] = request_id
        return response
