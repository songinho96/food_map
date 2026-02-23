from typing import List, Optional

from pydantic import BaseModel, Field


class RestaurantItem(BaseModel):
    name: str
    category: Optional[str] = None
    address: Optional[str] = None
    road_address: Optional[str] = None
    phone: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    source: str
    menu: List[str] = Field(default_factory=list)
    price_range: Optional[str] = None
    image_url: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    count: int
    items: List[RestaurantItem]
    warnings: List[str] = Field(default_factory=list)
