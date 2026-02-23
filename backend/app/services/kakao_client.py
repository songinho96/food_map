from __future__ import annotations

import os
from typing import List, Optional

import httpx

from app.models.schemas import RestaurantItem


class KakaoClient:
    base_url = "https://dapi.kakao.com/v2/local/search/keyword.json"

    def __init__(self) -> None:
        self.api_key = os.getenv("KAKAO_REST_API_KEY", "")

    async def search(
        self,
        query: str,
        size: int = 10,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
    ) -> List[RestaurantItem]:
        if not self.api_key:
            raise RuntimeError("Kakao credentials are not configured")

        headers = {"Authorization": f"KakaoAK {self.api_key}"}
        params = {
            "query": query,
            "size": min(max(size, 1), 15),
        }
        if lat is not None and lng is not None:
            params["y"] = lat
            params["x"] = lng

        timeout = httpx.Timeout(8.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(self.base_url, params=params, headers=headers)

        if resp.status_code in (401, 403):
            raise RuntimeError("Kakao authentication failed")
        if resp.status_code == 429:
            raise RuntimeError("Kakao rate limit exceeded")
        resp.raise_for_status()

        payload = resp.json()
        docs = payload.get("documents", [])

        normalized: List[RestaurantItem] = []
        for item in docs:
            lat_v = float(item["y"]) if item.get("y") else None
            lng_v = float(item["x"]) if item.get("x") else None
            normalized.append(
                RestaurantItem(
                    name=item.get("place_name", ""),
                    category=item.get("category_name"),
                    address=item.get("address_name"),
                    road_address=item.get("road_address_name"),
                    phone=item.get("phone"),
                    lat=lat_v,
                    lng=lng_v,
                    source="kakao",
                )
            )
        return normalized
