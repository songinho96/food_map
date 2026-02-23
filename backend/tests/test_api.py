from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import RestaurantItem

client = TestClient(app)


def test_search_success(monkeypatch):
    async def fake_naver_search(**kwargs):
        return [
            RestaurantItem(
                name="Test Place",
                category="Korean",
                address="Seoul A",
                road_address="Road A",
                phone="010-1111-2222",
                lat=37.1,
                lng=127.1,
                source="naver",
            )
        ]

    async def fake_kakao_search(**kwargs):
        return [
            RestaurantItem(
                name="Another Place",
                category="Cafe",
                address="Seoul B",
                road_address="Road B",
                phone="010-3333-4444",
                lat=37.2,
                lng=127.2,
                source="kakao",
            )
        ]

    monkeypatch.setattr("app.api.routes.naver_client.search", fake_naver_search)
    monkeypatch.setattr("app.api.routes.kakao_client.search", fake_kakao_search)

    response = client.get("/search", params={"query": "pizza"})
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["items"]) == 2


def test_search_empty_query_400():
    response = client.get("/search", params={"query": ""})
    assert response.status_code in (400, 422)


def test_search_provider_failure_fallback(monkeypatch):
    async def fail_naver(**kwargs):
        raise RuntimeError("Naver down")

    async def ok_kakao(**kwargs):
        return [
            RestaurantItem(
                name="Fallback Place",
                category="Korean",
                address="Seoul C",
                road_address="Road C",
                phone=None,
                lat=37.3,
                lng=127.3,
                source="kakao",
            )
        ]

    monkeypatch.setattr("app.api.routes.naver_client.search", fail_naver)
    monkeypatch.setattr("app.api.routes.kakao_client.search", ok_kakao)

    response = client.get("/search", params={"query": "ramen"})
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    assert data["items"][0]["source"] == "kakao"
    assert data["warnings"]


def test_search_all_providers_fail_returns_empty(monkeypatch):
    async def fail_naver(**kwargs):
        raise RuntimeError("Naver down")

    async def fail_kakao(**kwargs):
        raise RuntimeError("Kakao down")

    monkeypatch.setattr("app.api.routes.naver_client.search", fail_naver)
    monkeypatch.setattr("app.api.routes.kakao_client.search", fail_kakao)

    response = client.get("/search", params={"query": "ramen"})
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 0
    assert data["items"] == []
    assert len(data["warnings"]) == 2
