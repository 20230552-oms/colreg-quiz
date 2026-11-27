"""기능 기술서 '6. 완료 기준' 7가지를 확인하는 테스트.

모든 테스트는 pytest의 tmp_path에 만든 임시 DB를 쓰므로 instance/quiz.db를 건드리지 않는다.
"""
import ast
import json
import os
import sys

import pytest
from markupsafe import escape

# 프로젝트 폴더를 import 경로에 넣는다 (tests 폴더에서 실행해도 app, db를 찾도록)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
from app import create_app  # noqa: E402


@pytest.fixture
def app(tmp_path):
    """임시 DB 파일을 쓰는 테스트용 앱."""
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def client(app):
    return app.test_client()


def load_json_questions():
    with open(db.QUESTIONS_JSON, encoding="utf-8") as f:
        return json.load(f)


def session_value(client, key):
    """테스트 클라이언트의 세션 값을 읽는다."""
    with client.session_transaction() as sess:
        return sess.get(key)


def get_question(app, question_id):
    with app.app_context():
        return db.get_question(question_id)


def wrong_choice(answer):
    """정답이 아닌 보기 번호 하나를 돌려준다."""
    return 1 if answer != 1 else 2


def solve_all(app, client, category, correct_count):
    """퀴즈를 시작해 앞의 correct_count문제는 맞히고 나머지는 틀린 뒤 결과 화면을 돌려준다."""
    client.post("/start", data={"category": category})
    question_ids = session_value(client, "question_ids")
    for i, qid in enumerate(question_ids):
        answer = get_question(app, qid)["answer"]
        choice = answer if i < correct_count else wrong_choice(answer)
        client.post("/quiz", data={"choice": str(choice)})
        client.post("/next")
    return client.get("/result"), question_ids


# 1. 앱을 처음 켜면 문제 20개가 DB에 들어간다.
def test_1_처음_켜면_문제_20개(app):
    with app.app_context():
        assert db.count_questions() == 20


def test_1_다시_켜도_중복_적재_안됨(tmp_path):
    config = {"TESTING": True, "DATABASE": str(tmp_path / "test.db")}
    create_app(config)
    app = create_app(config)
    with app.app_context():
        assert db.count_questions() == 20


# 2. 퀴즈를 시작하면 중복 없이 10문제가 나온다. 분류를 고르면 그 분류 문제만 나온다.
def test_2_전체는_중복없이_10문제(client):
    client.post("/start", data={"category": "전체"})
    ids = session_value(client, "question_ids")
    assert len(ids) == 10
    assert len(set(ids)) == 10


@pytest.mark.parametrize("category", ["등화", "형상물"])
def test_2_분류별로_그_분류만(app, client, category):
    expected = min(10, sum(1 for q in load_json_questions() if q["category"] == category))
    client.post("/start", data={"category": category})
    ids = session_value(client, "question_ids")
    assert len(ids) == expected
    assert len(set(ids)) == expected
    for qid in ids:
        assert get_question(app, qid)["category"] == category


def test_2_형상물은_7문제(client):
    client.post("/start", data={"category": "형상물"})
    assert len(session_value(client, "question_ids")) == 7


# 3. 정답을 제출하면 "정답", 오답을 제출하면 "오답"과 정답·해설이 보인다.
def test_3_정답_제출(app, client):
    client.post("/start", data={"category": "전체"})
    q = get_question(app, session_value(client, "question_ids")[0])
    html = client.post("/quiz", data={"choice": str(q["answer"])}).get_data(as_text=True)
    assert '<p class="verdict ok">정답</p>' in html
    assert '<p class="verdict ng">' not in html


def test_3_오답_제출(app, client):
    client.post("/start", data={"category": "전체"})
    q = get_question(app, session_value(client, "question_ids")[0])
    html = client.post("/quiz", data={"choice": str(wrong_choice(q["answer"]))}).get_data(as_text=True)
    assert '<p class="verdict ng">오답</p>' in html
    # 화면에는 따옴표 등이 HTML 이스케이프되어 나오므로 같은 방식으로 바꿔서 비교한다
    correct_option = q["option" + str(q["answer"])]
    assert str(escape(f"{q['answer']}. {correct_option}")) in html
    assert str(escape(q["explanation"])) in html


# 4. 보기를 고르지 않고 제출하면 다음으로 넘어가지 않고 안내가 나온다.
def test_4_보기_없이_제출(client):
    client.post("/start", data={"category": "전체"})
    html = client.post("/quiz", data={}).get_data(as_text=True)
    assert "보기를 하나 골라 주세요" in html
    assert "1 / 10" in html
    assert session_value(client, "answers") == []

    # [다음 문제]를 눌러도 넘어가지 않는다
    client.post("/next")
    assert session_value(client, "index") == 0


# 5. 마지막 문제 뒤 결과 화면에 맞힌 개수와 정답률이 맞게 나온다.
def test_5_결과_화면(app, client):
    response, _ = solve_all(app, client, "전체", 7)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "10문제 중 7개 맞힘" in html
    assert "정답률 70%" in html


# 6. 퀴즈를 마치면 기록이 저장되고, 통계 화면의 분류별 정답률이 맞게 계산된다.
def test_6_기록_저장과_분류별_정답률(app, client):
    assert "아직 기록이 없습니다" in client.get("/stats").get_data(as_text=True)

    solve_all(app, client, "등화", 7)      # 등화 10문제 중 7개
    response, _ = solve_all(app, client, "형상물", 3)  # 형상물 7문제 중 3개
    # 결과 화면을 새로고침해도 두 번 저장되지 않는다
    client.get("/result")

    with app.app_context():
        attempts = db.recent_attempts(10)
        assert len(attempts) == 2
        rows = {r["category"]: r for r in db.category_stats()}
    assert (rows["등화"]["solved"], rows["등화"]["correct"]) == (10, 7)
    assert (rows["형상물"]["solved"], rows["형상물"]["correct"]) == (7, 3)

    html = client.get("/stats").get_data(as_text=True)
    assert "아직 기록이 없습니다" not in html
    assert "7/10" in html
    assert "3/7" in html
    # 분류별 표: 등화 10·7·70%, 형상물 7·3·43%
    compact = "".join(html.split())
    assert "<td>등화</td><td>10</td><td>7</td><td>70%</td>" in compact
    assert "<td>형상물</td><td>7</td><td>3</td><td>43%</td>" in compact


def test_시작_화면에_통계_링크(client):
    html = client.get("/").get_data(as_text=True)
    assert 'href="/stats"' in html
    assert "정답률 통계" in html


# 7. SQL은 모두 파라미터 바인딩(?)을 쓴다.
def module_string_constants(tree):
    """모듈 최상위에서 문자열 상수로 정의된 이름들."""
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return names


@pytest.mark.parametrize("filename", ["app.py", "db.py"])
def test_7_SQL은_파라미터_바인딩(filename):
    with open(os.path.join(ROOT, filename), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    constants = module_string_constants(tree)

    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("execute", "executemany", "executescript")):
            continue
        sql = node.args[0]
        # SQL은 고정 문자열(또는 고정 문자열 상수 이름)이어야 한다.
        # f-string(JoinedStr), + 연결·% 포맷(BinOp), .format() 호출(Call)은 실패
        is_literal = isinstance(sql, ast.Constant) and isinstance(sql.value, str)
        is_constant_name = isinstance(sql, ast.Name) and sql.id in constants
        assert is_literal or is_constant_name, f"{filename}:{node.lineno} SQL이 고정 문자열이 아님"

        # 값을 넘기는 경우 SQL 안의 ? 개수와 값 개수가 같아야 한다
        if is_literal and len(node.args) > 1 and isinstance(node.args[1], ast.Tuple):
            values = node.args[1].elts
            if not any(isinstance(v, ast.Starred) for v in values):
                assert sql.value.count("?") == len(values), f"{filename}:{node.lineno} ? 개수 불일치"
