"""Тести HTTP-рівня з підміною provider через Depends (ЛР5, вимога 6)."""
import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_style_provider
from app.infrastructure.providers.mock_style_provider import MockStyleProvider
from app.main import app


@pytest.fixture
def client():
    app.dependency_overrides[get_style_provider] = lambda: MockStyleProvider()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def broken_client():
    app.dependency_overrides[get_style_provider] = lambda: MockStyleProvider(fail=True)
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health_returns_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert "X-Request-ID" in r.headers


def test_recommend_success(client):
    r = client.post("/recommend", json={"description": "матовий бордо", "length": "short"})
    assert r.status_code == 200
    body = r.json()
    assert body["style"] == "matte"
    assert body["price"]["price_uah"] > 0
    assert body["request_id"]


def test_recommend_empty_description_returns_422(client):
    r = client.post("/recommend", json={"description": "", "length": "short"})
    assert r.status_code == 422
    assert r.json()["code"] == "validation_error"


def test_recommend_no_usable_result_returns_422_with_advice(client):
    r = client.post("/recommend", json={"description": "асдфгх йцукен", "length": "short"})
    assert r.status_code == 422
    assert r.json()["code"] == "no_usable_result"
    assert r.json()["advice"]


def test_provider_failure_returns_503_without_stacktrace(broken_client):
    r = broken_client.post("/recommend", json={"description": "френч", "length": "short"})
    assert r.status_code == 503
    assert r.json()["code"] == "ai_provider_error"
    assert "Traceback" not in r.text


def test_styles_endpoint(client):
    r = client.get("/styles")
    assert r.status_code == 200
    assert len(r.json()["styles"]) == 8
