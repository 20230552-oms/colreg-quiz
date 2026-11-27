# 2단계_문제DB. 문제 DB 만들기 (F1)

- 실행: Claude Code, 모드: `acceptEdits`, 소요: 38초
- 실행 위치: C:\Users\oms20\colreg-quiz (Windows PowerShell)

## 프롬프트 (단계적 한글 명령서 그대로)

> data/questions.json에 등화·형상물 문제 20개가 있어. 내용은 고치지 마.
> - db.py에 questions, attempts, answers 세 테이블을 만들어 줘 (기능 기술서 4. 데이터 항목 참고)
> - 앱이 시작될 때 테이블이 없으면 만들고, questions가 비어 있으면 questions.json을 읽어 넣어 줘 (CREATE TABLE IF NOT EXISTS)
> - app.py에 create_app() 앱 팩토리를 만들고, 첫 화면(/)에는 "문제 20개 준비됨"처럼 문제 수만 보여 줘
> 서버는 실행하지 말고 실행 명령만 알려 줘. 끝나면 '문제 DB'로 커밋해 줘.

## Claude 응답

2단계를 마쳤고 '문제 DB'로 커밋했습니다(`5bb400e`). `questions.json`은 고치지 않았고, 서버도 실행하지 않았습니다.

**만든 것**
- **`db.py`**
  - 기능 기술서 4장대로 `questions`, `attempts`, `answers` 세 테이블을 `CREATE TABLE IF NOT EXISTS`로 만듭니다.
  - 앱이 시작될 때 `questions`가 비어 있으면 `questions.json`을 읽어 넣습니다. 이미 문제가 있으면 다시 넣지 않습니다.
  - SQL은 모두 `?` 파라미터 바인딩을 씁니다.
- **`app.py`**
  - `create_app()` 앱 팩토리를 만들었습니다. DB 파일은 `instance/quiz.db`에 생깁니다.
  - 첫 화면(`/`)에는 "문제 20개 준비됨"만 보입니다.
  - 7단계 테스트에서 임시 DB를 쓸 수 있도록 `test_config`를 받게 해 두었습니다.

**확인한 것** (서버 없이, 임시 DB로 테스트 클라이언트 사용)
- 문제 20개가 들어갔습니다. 등화 13개, 형상물 7개입니다.
- 앱을 두 번 시작해도 문제가 중복으로 들어가지 않았습니다.
- 테이블 3개가 모두 만들어졌습니다.

**알아 둘 점**
- JSON의 `"Q01"` 같은 문제 코드는 데이터 항목에 없어서 저장하지 않았습니다. 대신 파일 순서대로 넣기 때문에 Q01이 id 1, Q02가 id 2가 됩니다.
- 확인하는 동안 빈 `instance` 폴더가 생겼습니다. `.gitignore`에 들어 있어서 커밋에는 영향이 없습니다.

**실행 명령 (PowerShell)**
```powershell
.\.venv\Scripts\python -m flask --app app run --debug
```
실행한 뒤 `http://127.0.0.1:5000`에 접속하면 "문제 20개 준비됨"이 보이고 `instance\quiz.db` 파일이 생깁니다.
