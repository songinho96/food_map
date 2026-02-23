from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx

from app.models.schemas import RestaurantItem


class GooglePlacesClient:
    base_url = "https://places.googleapis.com/v1/places:searchText"

    def __init__(self) -> None:
        self.api_key = os.getenv("GOOGLE_PLACES_API_KEY", "")

    async def search(
        self,
        query: str,
        size: int = 10,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
    ) -> List[RestaurantItem]:
        if not self.api_key:
            raise RuntimeError("Google Places credentials are not configured")

        payload: Dict[str, Any] = {
            "textQuery": query,
            "maxResultCount": min(max(size, 1), 20),
            "languageCode": "ko",
        }
        if lat is not None and lng is not None:
            payload["locationBias"] = {
                "circle": {
                    "center": {"latitude": lat, "longitude": lng},
                    "radius": 3000.0,
                }
            }

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": (
                "places.displayName,places.formattedAddress,"
                "places.location,places.nationalPhoneNumber,"
                "places.types,places.priceLevel"
            ),
        }

        timeout = httpx.Timeout(8.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(self.base_url, json=payload, headers=headers)

        if resp.status_code in (401, 403):
            raise RuntimeError("Google Places authentication failed")
        if resp.status_code == 429:
            raise RuntimeError("Google Places rate limit exceeded")
        resp.raise_for_status()

        data = resp.json()
        places = data.get("places", [])

        normalized: List[RestaurantItem] = []
        for place in places:
            display = place.get("displayName", {}) if isinstance(place, dict) else {}
            loc = place.get("location", {}) if isinstance(place, dict) else {}
            types = place.get("types", []) if isinstance(place, dict) else []
            price_level = place.get("priceLevel")

            category = ", ".join(types[:3]) if isinstance(types, list) else None
            price_range = str(price_level) if price_level is not None else None

            normalized.append(
                RestaurantItem(
                    name=(display.get("text") if isinstance(display, dict) else "") or "",
                    category=category,
                    address=place.get("formattedAddress"),
                    road_address=place.get("formattedAddress"),
                    phone=place.get("nationalPhoneNumber"),
                    lat=loc.get("latitude") if isinstance(loc, dict) else None,
                    lng=loc.get("longitude") if isinstance(loc, dict) else None,
                    source="google",
                    price_range=price_range,
                )
            )
        return normalized
