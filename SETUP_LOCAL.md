# Food App Local Setup (New Laptop)

이 문서는 새 노트북에서 프로젝트를 바로 실행하기 위한 초기 환경설정 가이드입니다.

## 1) 필수 설치

### macOS 기준
1. Homebrew 설치
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
2. Python 3 설치
```bash
brew install python
python3 --version
```
3. Flutter 설치
```bash
brew install --cask flutter
flutter --version
flutter doctor
```
4. Xcode 설치 (macOS/iOS 실행 시 필요)
- App Store에서 Xcode 설치
- 초기 실행 후 라이선스 동의

## 2) 프로젝트 준비

```bash
cd /path/to/food
```

## 3) 백엔드 설정 (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` 파일에 실제 키 입력:

```env
NAVER_CLIENT_ID=...
NAVER_CLIENT_SECRET=...
KAKAO_REST_API_KEY=...
GOOGLE_PLACES_API_KEY=
ALLOWED_ORIGINS=*
```

주의:
- `KAKAO_REST_API_KEY`는 반드시 REST API 키 사용 (JavaScript 키 아님)
- 현재 Google 검색 연동은 코드에서 임시 비활성화 상태

## 4) 프론트 설정 (Flutter)

```bash
cd ../flutter_app
flutter pub get
```

## 5) 실행

### 터미널 1: 백엔드
```bash
cd /path/to/food/backend
source .venv/bin/activate
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 터미널 2: Flutter 앱
```bash
cd /path/to/food/flutter_app
flutter run -d macos
```

## 6) 동작 확인

1. 백엔드 헬스체크
```bash
curl http://127.0.0.1:8000/health
```
정상 응답:
```json
{"status":"ok"}
```

2. 검색 API 확인
```bash
curl "http://127.0.0.1:8000/search?query=burger&size=5"
```

## 7) 자주 발생하는 문제

1. `Not Found` on `http://127.0.0.1:8000/`
- 루트(`/`) 엔드포인트가 없어서 정상
- `/health`, `/docs`, `/search`로 접속

2. Flutter에서 `Operation not permitted`
- macOS 네트워크 권한(entitlements) 이슈
- 현재 프로젝트에는 반영되어 있음. 재빌드 필요 시:
```bash
cd /path/to/food/flutter_app
flutter clean
flutter pub get
flutter run -d macos
```

3. 검색 결과가 0건 + warnings
- API 키 미설정 또는 인증 실패
- `.env` 값 재확인 후 백엔드 재시작

## 8) 테스트

```bash
cd /path/to/food/backend
source .venv/bin/activate
.venv/bin/pytest -q
```
