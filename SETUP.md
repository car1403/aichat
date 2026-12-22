# AI Chat API 설치 및 실행

저장소 루트에서 Python 3.12로 가상환경을 만듭니다.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn src.app.main:app --host 127.0.0.1 --port 8000
```

**macOS / Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn src.app.main:app --host 127.0.0.1 --port 8000
```

`.env`가 이미 있으면 복사 명령을 생략합니다. 실행 후 `http://127.0.0.1:8000/`에서 홈을 엽니다. `/health`에서 서버 응답을, `/docs`에서 API 목록을 확인할 수 있습니다.

## Supabase와 Gemini 연결

1. Supabase SQL Editor에서 [스키마](sql/schema.sql)를 실행해 `aichat` 테이블을 만듭니다. Supabase 대시보드에서 `aichat`의 RLS를 활성화하고 공개 접근 정책이 없는지 확인합니다. 채팅 API는 서버용 키로 테이블에 접근합니다.
2. `.env`에 `SUPABASE_URL`과 서버 전용 `SUPABASE_SERVICE_ROLE_KEY`를 설정합니다. Gemini에는 `GEMINI_API_KEY`와 `GEMINI_MODEL`을 설정합니다. 선택적으로 인증된 채팅 API를 사용하려면 `SUPABASE_PUBLISHABLE_KEY`를 추가로 설정합니다.
3. 홈에서 기능을 바로 선택합니다. 게시판과 상품은 방문자 모두에게 공유되며, 등록·수정·삭제도 가능합니다. 방문자 채팅 기록은 브라우저의 30일 쿠키로 구분됩니다. 브라우저에서 쿠키를 삭제하면 새 방문자 대화가 시작됩니다.

API에서 채팅을 사용할 때는 요청 본문에 `question`을 보내고, 응답 쿠키를 후속 요청에 유지합니다. Supabase 사용자 토큰으로 호출한 새 채팅은 `user_id`에 계정별 접두사를 사용해 저장합니다. 과거 계정 기록을 연결하려면 기존 소유권을 검증한 뒤 해당 행의 `user_id`를 별도로 이전해야 합니다.

## 게시판·상품 데이터

게시판과 상품은 각각 `data/board.json`, `data/item.json`에 저장됩니다. 이전 Supabase 테이블의 데이터가 있다면 새 화면에서 첫 등록을 하기 전에 아래 명령으로 복사할 수 있습니다. 이 명령은 Supabase에서는 조회만 수행하며, 이미 생성된 로컬 파일은 덮어쓰지 않습니다.

```powershell
.\.venv\Scripts\python.exe -m src.db.import_legacy
```

macOS와 Linux에서는 `.venv/bin/python`을 사용합니다. 배포할 때는 `data/` 경로에 쓰기 권한과 영속 저장 공간을 제공하세요.

## 의류 상품 카탈로그 API

[스키마](sql/schema.sql)를 적용한 Supabase에서 `/item/catalog`로 공개 상품을 조회합니다. 카테고리(`category`), 정렬(`sort=newest|price_asc|price_desc`), 범위(`offset`, `limit`)를 지정할 수 있습니다.

관리 API는 `/item/catalog/admin/products`에서 시작합니다. `.env`에 `SUPABASE_PUBLISHABLE_KEY`와 `SHOP_ADMIN_USER_IDS`를 설정하고, Swagger의 **Authorize**에 설정된 관리자 계정의 Supabase access token을 입력합니다. 신규 상품은 비공개로 생성되며 옵션 등록 후 게시할 수 있습니다.

## 로컬 회귀 테스트

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s src/test -p "test_*.py"
```

macOS와 Linux에서는 `.venv/bin/python`을 사용합니다. 테스트는 Supabase와 Gemini를 모의 객체로 대체합니다.
