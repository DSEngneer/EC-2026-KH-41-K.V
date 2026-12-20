import json
import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, install, metrics

client = TestClient(app)


def test_response_has_request_id_header():
    response = client.get("/health")

    assert len(response.headers["X-Request-ID"]) == 8


def test_request_ids_differ_between_requests():
    first = client.get("/health").headers["X-Request-ID"]
    second = client.get("/health").headers["X-Request-ID"]

    assert first != second


def test_metrics_count_every_status_code():
    metrics.reset()
    client.get("/health")
    client.get("/items/987654")
    client.post("/items", json={"title": ""})

    snapshot = client.get("/metrics").json()

    assert snapshot["requests_total"] == 3
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"] == {"200": 1, "404": 1, "422": 1}
    assert snapshot["duration_ms_p95"] > 0


def test_request_line_is_json_with_required_fields(caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        client.get("/items/987654")

    record = next(r for r in caplog.records if r.getMessage() == "request")
    line = json.loads(JsonFormatter().format(record))

    assert line["level"] == "warning"
    assert line["status"] == 404
    assert line["path"] == "/items/987654"
    assert line["ts"].endswith("+00:00")
    assert {"request_id", "method", "duration_ms"} <= set(line)


def test_unhandled_exception_is_logged_and_counted_as_500(caplog):
    broken = FastAPI()
    install(broken)

    @broken.get("/boom")
    def boom():
        raise RuntimeError("зламано")

    metrics.reset()
    with caplog.at_level(logging.INFO, logger="app"):
        response = TestClient(broken, raise_server_exceptions=False).get("/boom")

    record = next(r for r in caplog.records if r.getMessage() == "request")
    assert response.status_code == 500
    assert record.levelname == "ERROR"
    assert record.fields["status"] == 500
    assert record.fields["error"] == "RuntimeError"
    assert metrics.snapshot()["errors_total"] == 1
