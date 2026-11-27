# 선박 등화·형상물 퀴즈

국제해상충돌예방규칙(COLREG) 제23~30조의 등화·형상물을 보고 선박 종류를 맞히는 퀴즈 웹앱입니다.
해기사 시험을 준비하는 항해 전공 학생과 승선실습생이 혼자 연습할 수 있게 만들었습니다.
Flask와 SQLite로 동작하며 인터넷 연결 없이 쓸 수 있습니다.

## 기능

- **분류 선택**: 전체·등화·형상물 중 하나를 골라 퀴즈를 시작합니다.
- **문제 풀이**: 중복 없이 최대 10문제가 나옵니다(형상물은 7문제). 상황 설명을 읽고 보기 4개 중 하나를 고릅니다.
- **채점과 해설**: 제출하면 바로 정답·오답과 정답 보기, 해설을 보여 줍니다.
- **결과**: 맞힌 개수, 정답률, 틀린 문제 목록을 보여 주고 기록을 저장합니다.
- **정답률 통계** (`/stats`): 최근 기록 10개, 분류별 정답률, 정답률이 낮은 문제 5개를 보여 줍니다.

문제 20개는 `data/questions.json`에 있고, 앱을 처음 켤 때 DB(`instance/quiz.db`)에 들어갑니다.

## 설치

Windows PowerShell에서 프로젝트 폴더로 이동한 뒤 실행합니다. Python 3.10 이상이 필요합니다.

```powershell
# 가상환경 만들기 (처음 한 번)
python -m venv .venv

# 가상환경 활성화
.\.venv\Scripts\Activate.ps1

# 패키지 설치
.\.venv\Scripts\python -m pip install -r requirements.txt
```

`Activate.ps1` 실행이 막히면 아래 명령을 한 번 실행한 뒤 다시 시도합니다.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 실행

```powershell
.\.venv\Scripts\python -m flask --app app run --debug
```

브라우저에서 <http://127.0.0.1:5000> 을 엽니다. 서버를 끄려면 PowerShell 창에서 `Ctrl+C`를 누릅니다.

## 테스트

```powershell
.\.venv\Scripts\python -m pytest -v
```

`tests/test_app.py`가 기능 기술서의 완료 기준 7가지를 확인합니다.
테스트는 임시 DB를 쓰므로 `instance/quiz.db`의 기록은 바뀌지 않습니다.
