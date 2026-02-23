# Restaurant Finder MVP

## File Tree
```text
backend/
  app/
    main.py
    api/routes.py
    models/schemas.py
    services/naver_client.py
    services/kakao_client.py
  tests/test_api.py
  .env.example
  requirements.txt
  README.md
flutter_app/
  lib/
    main.dart
    screens/search_screen.dart
    services/api_service.dart
    widgets/restaurant_card.dart
  pubspec.yaml
  README.md
```

## Implementation Plan (Completed)
1. Backend scaffold + API clients
2. Search aggregation + dedupe + error handling
3. Health/search endpoints + CORS + env config
4. Pytest test cases (3)
5. Flutter UI (search/list/map/detail)
6. Docs and run instructions

## Quick Start
1. Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

2. Flutter
```bash
cd flutter_app
flutter pub get
flutter run
```

## TODO
- Integrate real menu/price/image enrichment (currently `menu`, `price_range`, `image_url` are placeholder/null).
- Add Google Places optional merge and ranking strategy.
- Add pagination and query caching.
