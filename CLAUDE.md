# CLAUDE.md

## 프로젝트 목적

선박 등화·형상물 퀴즈 웹앱 (COLREG 제23~30조).
해기사 시험을 준비하는 항해 전공 학생과 승선실습생이 등화·형상물을 보고 선박 종류를 판단하는 연습을 한다.
자세한 기능은 `docs/01_기능기술서.md`, 진행 단계는 `docs/02_단계적_한글_명령서.md`를 따른다.

- 기술: Flask + SQLite (외부 패키지는 Flask, pytest만)
- 인터넷·외부 API 없이 동작
- 화면 문구는 모두 한글

## 폴더 구조 (계획)

```
colreg-quiz/
├─ app.py              # create_app() 앱 팩토리, 라우트 (/, /quiz, /result, /stats)
├─ db.py               # SQLite 연결, 테이블 생성, questions.json 초기 적재
├─ templates/          # Jinja2 HTML 템플릿
├─ static/             # CSS
├─ data/
│  └─ questions.json   # 문제 20개 (내용 수정 금지)
├─ instance/           # SQLite DB 파일 (git 제외)
├─ tests/
│  └─ test_app.py      # pytest 테스트 (임시 DB 사용)
├─ docs/               # 기능 기술서, 단계적 명령서
├─ requirements.txt
└─ CLAUDE.md
```

## 규칙

- Windows PowerShell 기준으로 명령을 안내한다.
- 서버는 Claude가 실행하지 않는다. 실행 명령만 알려 준다.
- SQL은 반드시 `?` 파라미터 바인딩을 쓴다. 문자열 연결·f-string으로 SQL을 만들지 않는다.
- 코드 주석은 한글로 쓴다.
- 요청하지 않은 기능은 추가하지 않는다.

## 자주 쓰는 명령 (PowerShell)

```powershell
# 가상환경 활성화
.\.venv\Scripts\Activate.ps1

# 패키지 설치
.\.venv\Scripts\python -m pip install -r requirements.txt

# 서버 실행
.\.venv\Scripts\python -m flask --app app run --debug

# 테스트
.\.venv\Scripts\python -m pytest -v
```
