from __future__ import annotations

import os
import re
from typing import List, Optional

import httpx

from app.models.schemas import RestaurantItem


class NaverClient:
    base_url = "https://openapi.naver.com/v1/search/local.json"

    def __init__(self) -> None:
        self.client_id = os.getenv("NAVER_CLIENT_ID", "")
        self.client_secret = os.getenv("NAVER_CLIENT_SECRET", "")

    @staticmethod
    def _strip_html(text: str) -> str:
        return re.sub(r"<[^>]*>", "", text or "").strip()

    async def search(
        self,
        query: str,
        size: int = 10,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
    ) -> List[RestaurantItem]:
        if not self.client_id or not self.client_secret:
            raise RuntimeError("Naver credentials are not configured")

        headers = {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret,
        }
        params = {
            "query": query,
            "display": min(max(size, 1), 50),
            "start": 1,
            "sort": "random" if lat is None or lng is None else "comment",
        }

        timeout = httpx.Timeout(8.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(self.base_url, params=params, headers=headers)

        if resp.status_code in (401, 403):
            raise RuntimeError("Naver authentication failed")
        if resp.status_code == 429:
            raise RuntimeError("Naver rate limit exceeded")
        resp.raise_for_status()

        payload = resp.json()
        items = payload.get("items", [])

        normalized: List[RestaurantItem] = []
        for item in items:
            mapx = item.get("mapx")
            mapy = item.get("mapy")

            lat_v = float(mapy) / 1e7 if mapy and str(mapy).isdigit() else None
            lng_v = float(mapx) / 1e7 if mapx and str(mapx).isdigit() else None

            normalized.append(
                RestaurantItem(
                    name=self._strip_html(item.get("title", "")),
                    category=item.get("category"),
                    address=item.get("address"),
                    road_address=item.get("roadAddress"),
                    phone=item.get("telephone"),
                    lat=lat_v,
                    lng=lng_v,
                    source="naver",
                )
            )
        return normalized
