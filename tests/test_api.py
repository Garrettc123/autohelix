"""Both entry points start with only requirements.txt installed: main.py (Vercel) and src.api.main (Docker)."""
from fastapi.testclient import TestClient

import main
from src.api.main import app


def test_vercel_app_is_healthy():
    assert TestClient(main.app).get("/health").json()["status"] == "healthy"


def test_live_telemetry_returns_events():
    body = TestClient(app).get("/stream/live").json()
    assert body["count"] == len(body["events"]) == 5


def test_recovery_order_puts_every_dependency_first():
    services = {"web": 1.0, "api": 2.0, "db": 5.0, "cache": 1.5}
    dependencies = {"api": ["db", "cache"], "web": ["api"]}
    r = TestClient(app).post("/optimize/recovery", json={"id": "i-1", "services": services, "dependencies": dependencies})
    assert r.status_code == 200
    order = r.json()["optimal_sequence"]
    assert sorted(order) == sorted(services)
    for service, needs in dependencies.items():
        assert all(order.index(n) < order.index(service) for n in needs)
