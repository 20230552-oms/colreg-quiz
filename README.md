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

## 15주 발표자료 (해사소프트웨어 10번째 과제)

- 발표자료: [`발표자료/15주_발표_1-03_선박등화형상물퀴즈.pptx`](발표자료/15주_발표_1-03_선박등화형상물퀴즈.pptx) (15장, 발표 메모 포함)
- 미니프로젝트 주제: **1-03 항해 | 선박 등화·형상물 퀴즈** — 상황 설명을 보고 선박 종류 맞히기(COLREG), 해설 표시 / 기술 F (Flask + SQLite)
- 발표자: 20230552 오명석

### 개발 방법 (쉬운 Claude 코딩 방법02)

1. Claude 채팅으로 [기능 기술서](docs/01_기능기술서.md)와 [단계적 한글 명령서](docs/02_단계적_한글_명령서.md)를 만들었습니다.
2. 명령서를 한 단계씩 Claude Code에 넣어 실행했습니다. 단계마다 넣은 명령과 Claude의 응답은 [`claude_log/`](claude_log)에 남겼습니다.
3. 단계가 끝날 때마다 브라우저로 직접 확인하고 캡처했습니다([`captures/`](captures)).

**고쳐서 다시 실행한 단계**

- **6단계:** 처음 명령이 `/stats 화면을 만들어 줘.`처럼 `/`로 시작했습니다. 그래서 Claude Code가 이를 자기 내장 명령으로 처리했고, 3초 만에 아무것도 바뀌지 않은 채 끝났습니다. 첫 줄을 바꿔 다시 실행했습니다. 실패 로그는 `claude_log/6단계_정답률통계_실패1.md`에 남겨 두었습니다.
- **7단계:** 테스트 1개가 실패했습니다. 해설의 `'`가 HTML에서 `&#39;`로 바뀌어 나오는데 테스트가 원래 글자를 찾고 있었기 때문입니다. Claude가 앱 코드는 그대로 두고 테스트만 고쳤습니다.
- **8단계(점검 후 추가):** 7단계까지 끝낸 뒤 직접 점검해 보니, 시작 화면에서 통계로 가는 버튼이 없었습니다. 기능 기술서와 다른 부분이라 명령을 하나 더 만들어 추가했습니다.

### 테스트 결과

`.\.venv\Scripts\python -m pytest -v`를 실행한 결과 **14 passed**였습니다([`docs/pytest_결과.txt`](docs/pytest_결과.txt)). 기능 기술서의 완료 기준 7가지를 테스트로 옮긴 것입니다.

| 시작 | 문제 | 오답·해설 | 결과 | 통계 |
|---|---|---|---|---|
| ![](captures/web_step8_start.jpg) | ![](captures/web_step3_quiz.jpg) | ![](captures/web_step4_wrong.jpg) | ![](captures/web_step5_result.jpg) | ![](captures/web_step6_stats.jpg) |

### 밝혀 둘 점 (한계)

- Claude Code는 VS Code 채팅창이 아니라 PowerShell에서 `claude -p`(헤드리스 모드)로 실행했습니다.
- 문제 20개와 해설은 Claude 채팅이 작성했고, COLREG 제23~30조와 대조했습니다. 다만 전문가 검수는 받지 않았습니다.
- 기능 기술서의 선택 기능 두 가지는 제외했습니다. F6(문제 등록·수정·삭제)과 F7(등화 그림)입니다.
- 로그인 기능이 없어서 기록은 한 사람용입니다.
