# 04 환경 설치·챕터 실행·통합 복습

[전체 목차](README.md) · [DB·SQL 초보자 안내](DATABASE-SETUP.md) · [Supabase 상세 설정](part-02/04-supabase-setup/SUPABASE-SETUP.md)

## 1. Python 환경 준비

VS Code에서 ktai-04-genai-app 폴더를 엽니다. requirements.txt·my-app·part-01이 보이는 위치입니다. 새 Terminal을 열어 아래를 실행합니다.

앞 과정에서 설치한 Python을 사용합니다. 예제는 Python 3.10 이상 문법을 사용합니다. 버전은 Windows에서 `py --version`, macOS에서 `python3 --version`으로 확인합니다.

Windows PowerShell:

```powershell
py -m venv .venv
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

macOS:

```bash
python3 -m venv .venv
python.exe -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

.venv가 이미 있으면 첫 줄은 생략합니다. Python: Select Interpreter에서 04의 .venv를 선택합니다. Windows는 .venv/Scripts/python.exe, macOS는 .venv/bin/python입니다.

Supabase는 2.16 이상을 사용합니다. 예전 2.10 환경은 새 Secret key를 연결 단계에서 거부할 수 있습니다. 위 requirements 설치 명령을 다시 실행하면 필요한 버전으로 갱신됩니다.

## 2. 설정 파일 준비

04 최상위 .env.example을 복사해 .env로 바꿉니다. my-app 안에 중복해서 만들지 않습니다. .env.txt가 되지 않도록 확인합니다. 실제 키는 .env에만 저장하고 양식에는 넣지 않습니다.

| 시점 | 입력 |
|---|---|
| Part 01 | 비워도 가능 |
| Part 02 | SUPABASE_URL·SUPABASE_SERVICE_ROLE_KEY |
| Part 04 | 사용할 모델의 API 키·모델 ID 또는 OLLAMA_PORT |

db.py와 llm.py에 직접 작성하는 load_dotenv()가 상위 폴더의 .env를 찾습니다. 설정을 바꾸면 실행 파일을 새로 실행하고 서버도 재시작합니다.

## 3. 챕터 서버 실행

각 챕터 README의 명령으로 해당 폴더에서 실행합니다. 첫 서버 예시입니다.

Windows PowerShell (과정 최상위에서 새 Terminal):

```powershell
cd part-01\01-create-server
..\..\.venv\Scripts\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

macOS:

```bash
cd part-01/01-create-server
../../.venv/bin/python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

http://127.0.0.1:8000/health 와 http://127.0.0.1:8000/docs 를 엽니다. app:app은 현재 폴더의 app.py와 그 안의 app 객체를 가리킵니다. app.py를 Run Python File로 실행하는 것만으로 서버가 켜지지는 않습니다.

서버 Terminal은 켜 둡니다. 챕터를 바꿀 때는 Ctrl+C로 종료하고 새 폴더에서 실행합니다. 같은 8000 포트에 서버 두 개를 켜지 않습니다. Part 01 메모는 서버가 재시작되면 사라지고, Part 03 DB 메모는 남습니다.

## 4. 일반 Python 프로그램과 복습

Part 02, 10·13·14단원은 서버 없이 작은 Python 파일을 실행합니다. 예를 들어 과정 최상위의 새 Terminal에서:

```powershell
cd part-02\05-create-read
..\..\.venv\Scripts\python.exe crud_create.py
```

macOS는 `../../.venv/bin/python crud_create.py`입니다. 다음 조회 프로그램에 사용할 ID를 복사합니다. 실습 DB는 같은 Supabase 프로젝트를 사용합니다.

my-app은 Part 마지막에 직접 작성하는 별도 복습 프로젝트입니다. [실행 안내](my-app/README.md)를 따릅니다. 챕터 폴더와 my-app은 깊이가 달라 Python 실행 경로도 다릅니다.

## 5. Supabase 연결

[상세 안내](part-02/04-supabase-setup/SUPABASE-SETUP.md)에서 가입 → 프로젝트 → URL·서버용 Secret key → SQL → Python SELECT를 진행합니다. 이 수업은 별도 Docker DB가 필요하지 않습니다.

04단원에서 메모 테이블, 11단원에서 상담 테이블을 만듭니다. 기존 테이블을 삭제하지 않습니다. DB 비밀번호·Publishable key를 서버용 키 자리에 넣지 않습니다.

## 6. 실제 모델 연결

이전 LLM·프롬프트 과정에서 연결한 모델 하나를 먼저 사용합니다. 해당 단원의 provider도 같은 제공사로 맞춥니다.

| provider | .env 설정 |
|---|---|
| openai | OPENAI_API_KEY·OPENAI_MODEL |
| gemini | GEMINI_API_KEY·GEMINI_MODEL |
| qwen·kt | OLLAMA_PORT와 앞 과정에서 준비한 실행 가능한 로컬 모델 |

챕터의 llm.py에서 자신의 제공사 분기를 읽고 질문을 바꿔 실행합니다. Part 04 복습 때 같은 구조를 my-app에 직접 작성합니다. 키는 코드에 직접 쓰지 않습니다.

## 문제가 생기면

| 증상 | 확인 |
|---|---|
| app 객체를 찾지 못함 | 현재 챕터의 app.py와 app = FastAPI() 객체가 있는지 |
| 모듈 없음 | 04 .venv·requirements 설치, 내 파일의 import 이름 |
| 포트 사용 중 | 이전 서버 Terminal을 Ctrl+C로 종료 |
| 새 함수가 Swagger에 없음 | 저장·서버 오류 로그·/docs 새로고침, 중복 주소 제거 |
| DB 직접 파일에서 오류 | 같은 프로젝트 URL·키·테이블·실제 ID |
| 422 | 요청 필드·빈 값·UUID·true/false 형식 |
| 404 | 09단원 이후 구현한 없는 ID 처리, 실제 생성 ID 확인 |
| 502 | 모델 키·모델 ID·연결·사용량 |
| 503 | 내가 구현한 DBError 처리와 Supabase 설정 |

08단원은 정상 DB 연결을 먼저 작성하고 09단원에서 오류 응답을 구현합니다. 질문할 때는 직접 작성한 파일·함수·입력·오류를 적고 키는 지웁니다.

## 7. Part 06 화면 실행

[Part 06](part-06/README.md)도 같은 .venv·.env를 사용합니다. 각 챕터의 app.py를 Uvicorn으로 실행하고 http://127.0.0.1:8000 에 접속합니다. 16단원은 DB·LLM 없이 시작하며, 17단원부터 기존 DB를 사용합니다. 화면 코드와 API는 같은 서버에서 제공하므로 별도 Live Server는 사용하지 않습니다.

## 8. Render 첫 배포

Part 01을 마친 뒤 [작은 서버 배포](part-01/03a-render-deploy/README.md)를 진행합니다. [상세 설정](RENDER-DEPLOY.md)은 로컬 주소·GitHub 게시·Root Directory·Build/Start Command·배포 확인을 차례로 설명합니다. Git 작업은 VS Code 화면을 사용합니다.
