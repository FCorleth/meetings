from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


class FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, statement):
        return None


class FakeHealthEngine:
    def connect(self):
        return FakeConnection()


class FakeFallingEngine:
    def connect(self):
        raise RuntimeError("database unavailable")


def test_health_check_when_db_is_not_configured(monkeypatch):
    monkeypatch.setattr(main, "engine", None)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "database": {"status": "not_configured"},
    }


def test_health_check_when_db_is_healthy(monkeypatch):
    monkeypatch.setattr(main, "engine", FakeHealthEngine())

    response = client.get("/health")
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "ok"
    assert body["database"]["status"] == "ok"
    assert isinstance(body["database"]["latency_ms"], (int, float))


def test_health_check_when_db_fails(monkeypatch):
    monkeypatch.setattr(main, "engine", FakeFallingEngine())

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "database": {"status": "error"},
    }
