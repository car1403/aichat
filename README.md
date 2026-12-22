# 결 스튜디오 (GYEOL STUDIO)

의류 컬렉션을 둘러보고 상품의 색상·사이즈·품절 여부를 확인할 수 있는 쇼핑몰 프로젝트입니다. FastAPI가 API와 HTML·CSS·JavaScript 화면을 제공하며, Supabase가 쇼핑몰 카탈로그와 AI 채팅 이력을 저장합니다.

## 주요 화면

| 화면 | 주소 | 기능 |
| --- | --- | --- |
| [쇼핑몰 홈](http://127.0.0.1:8000/) | `/` | 의류 컬렉션과 최신 상품 탐색 |
| [상품 목록](http://127.0.0.1:8000/ui/items) | `/ui/items` | 카테고리 필터, 가격 정렬, 상품 상세와 옵션별 재고 표시 |
| [게시판](http://127.0.0.1:8000/ui/board) | `/ui/board` | 글 조회·등록·수정·삭제 |
| [AI 채팅](http://127.0.0.1:8000/ui/chat) | `/ui/chat` | Gemini 채팅과 브라우저별 대화 이력 |
| [기존 상품 관리](http://127.0.0.1:8000/ui/items?view=legacy) | `/ui/items?view=legacy` | 기존 상품 조회·등록·수정·삭제 |
| [Swagger](http://127.0.0.1:8000/docs) | `/docs` | API 문서와 요청 실행 |

## 로컬 실행

Python 3.12가 설치된 Windows에서 저장소 루트를 열고 아래 명령을 실행합니다. 기존 `.venv`를 재사용할 경우 첫 줄을 생략합니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m uvicorn src.app.main:app --host 127.0.0.1 --port 8000
```

[홈](http://127.0.0.1:8000/)을 열고 [서버 상태](http://127.0.0.1:8000/health)를 확인합니다. macOS·Linux 명령과 자세한 설정은 [SETUP.md](SETUP.md)에 있습니다.

## 데이터베이스와 환경 변수

실제 상품을 조회하려면 Supabase SQL Editor에서 [sql/schema.sql](sql/schema.sql)을 실행하고 `.env`를 설정합니다. 공개 상태의 상품이 등록되어야 목록에 표시됩니다. 카탈로그 API에 연결할 수 없으면 화면에서 예시 상품임을 표시합니다.

| 목적 | 환경 변수 |
| --- | --- |
| Supabase 연결 | `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` |
| 관리자 카탈로그 API | `SUPABASE_PUBLISHABLE_KEY`, `SHOP_ADMIN_USER_IDS` |
| AI 채팅 | `GEMINI_API_KEY`, `GEMINI_MODEL` |

값의 형식은 [.env.example](.env.example)을 참고합니다. 서버용 키와 Gemini API 키는 서버의 `.env`에 보관합니다.

- **Supabase** — `product`는 상품 기본 정보, `product_variant`는 SKU와 색상·사이즈별 재고, `aichat`은 대화 이력을 저장합니다. 스키마에는 이전 설치와의 호환을 위해 `board`와 `item` 정의도 포함합니다.
- **게시판과 기존 상품** — Supabase의 `board`, `item`을 사용합니다. 이전 JSON 파일은 백업으로 보관합니다.

공개 카탈로그 API는 `GET /item/catalog`와 `GET /item/catalog/{product_id}`입니다. 상품 등록과 재고 관리는 `/item/catalog/admin/products` 아래에서 관리자 토큰으로 실행할 수 있습니다. 신규 상품은 비공개로 만들어지며 옵션 등록 후 게시할 수 있습니다.

## 개발과 테스트

- [백엔드 계획](backend_plan.md)
- [프론트엔드 계획](FRONTEND_PLAN.md)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s src/test -p 'test_*.py'
```

로컬 테스트는 Supabase와 Gemini를 모의 객체로 대체합니다. 관리자 웹 화면, 장바구니, 주문, 결제는 후속 단계입니다.
