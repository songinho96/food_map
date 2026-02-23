# Restaurant Finder Backend

## 1) Setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in real API keys in `.env`.
- `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET`
- `KAKAO_REST_API_KEY`
- `GOOGLE_PLACES_API_KEY`

## 2) Run
```bash
uvicorn app.main:app --reload --port 8000
```

## 3) Test
```bash
PYTHONPATH=. pytest -q
```

## 4) API Examples
Health check:
```bash
curl "http://localhost:8000/health"
```

Search:
```bash
curl "http://localhost:8000/search?query=burger&size=5"
```

Example response:
```json
{
  "query": "burger",
  "count": 1,
  "items": [
    {
      "name": "Example Store",
      "category": "Food > Burger",
      "address": "...",
      "road_address": "...",
      "phone": "...",
      "lat": 37.5,
      "lng": 127.0,
      "source": "kakao",
      "menu": [],
      "price_range": null,
      "image_url": null
    }
  ],
  "warnings": []
}
```
