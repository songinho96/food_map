from __future__ import annotations

import re
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import RestaurantItem, SearchResponse
from app.services.kakao_client import KakaoClient
from app.services.naver_client import NaverClient

router = APIRouter()

naver_client = NaverClient()
kakao_client = KakaoClient()
# Google Places is temporarily disabled.
# from app.services.google_client import GooglePlacesClient
# google_client = GooglePlacesClient()


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


def _normalize_for_dedupe(value: Optional[str]) -> str:
    text = (value or "").lower()
    return re.sub(r"[^a-z0-9가-힣]", "", text)


def _dedupe(items: List[RestaurantItem]) -> List[RestaurantItem]:
    seen = set()
    deduped: List[RestaurantItem] = []

    for item in items:
        key = (
            _normalize_for_dedupe(item.name),
            _normalize_for_dedupe(item.road_address or item.address),
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


@router.get("/search", response_model=SearchResponse)
async def search_restaurants(
    query: str = Query(min_length=1),
    lat: Optional[float] = Query(default=None),
    lng: Optional[float] = Query(default=None),
    size: int = Query(default=10, ge=1, le=20),
) -> SearchResponse:
    if not query.strip():
        raise HTTPException(status_code=400, detail="No query parameter provided")

    warnings: List[str] = []
    merged: List[RestaurantItem] = []

    try:
        merged.extend(await naver_client.search(query=query, size=size, lat=lat, lng=lng))
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"Naver failed: {exc}")

    try:
        merged.extend(await kakao_client.search(query=query, size=size, lat=lat, lng=lng))
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"Kakao failed: {exc}")

    # Google Places is temporarily disabled.
    # try:
    #     merged.extend(await google_client.search(query=query, size=size, lat=lat, lng=lng))
    # except Exception as exc:  # noqa: BLE001
    #     warnings.append(f"Google failed: {exc}")

    # Return an empty result instead of hard failure so clients can render
    # a graceful "no result" state when provider keys/network are unavailable.
    if not merged and warnings:
        return SearchResponse(
            query=query,
            count=0,
            items=[],
            warnings=warnings,
        )

    deduped = _dedupe(merged)

    return SearchResponse(
        query=query,
        count=len(deduped),
        items=deduped,
        warnings=warnings,
    )
