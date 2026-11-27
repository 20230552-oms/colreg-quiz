import json
import os
import sqlite3

from flask import current_app, g

# 문제 데이터 파일 경로
QUESTIONS_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "questions.json")

SCHEMA = """
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    situation TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    answer INTEGER NOT NULL CHECK (answer BETWEEN 1 AND 4),
    explanation TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    category TEXT NOT NULL,
    total INTEGER NOT NULL,
    correct INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL REFERENCES attempts(id),
    question_id INTEGER NOT NULL REFERENCES questions(id),
    chosen INTEGER NOT NULL,
    is_correct INTEGER NOT NULL
);
"""


def get_db():
    """요청마다 하나의 DB 연결을 만들어 g에 저장해 두고 재사용한다."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    """요청이 끝나면 DB 연결을 닫는다."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """테이블이 없으면 만들고, questions가 비어 있으면 questions.json을 읽어 넣는다."""
    db = get_db()
    db.executescript(SCHEMA)

    count = db.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    if count == 0:
        with open(QUESTIONS_JSON, encoding="utf-8") as f:
            items = json.load(f)
        # 파일 순서대로 넣으므로 Q01 → id 1, Q02 → id 2 ... 가 된다
        for item in items:
            db.execute(
                "INSERT INTO questions (category, situation, option1, option2, option3, option4, answer, explanation)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    item["category"],
                    item["situation"],
                    *item["options"],
                    item["answer"],
                    item["explanation"],
                ),
            )
        db.commit()


def count_questions():
    """저장된 문제 수를 돌려준다."""
    return get_db().execute("SELECT COUNT(*) FROM questions").fetchone()[0]


def pick_question_ids(category, limit=10):
    """분류에서 최대 limit개 문제 id를 중복 없이 무작위로 뽑는다. '전체'면 모든 분류에서 뽑는다."""
    if category == "전체":
        rows = get_db().execute(
            "SELECT id FROM questions ORDER BY RANDOM() LIMIT ?", (limit,)
        ).fetchall()
    else:
        rows = get_db().execute(
            "SELECT id FROM questions WHERE category = ? ORDER BY RANDOM() LIMIT ?",
            (category, limit),
        ).fetchall()
    return [row["id"] for row in rows]


def get_question(question_id):
    """id로 문제 한 개를 돌려준다."""
    return get_db().execute(
        "SELECT * FROM questions WHERE id = ?", (question_id,)
    ).fetchone()


def save_attempt(category, total, correct, answers):
    """퀴즈 한 회차를 attempts에, 문제별 답을 answers에 저장하고 attempt id를 돌려준다."""
    db = get_db()
    cur = db.execute(
        "INSERT INTO attempts (category, total, correct) VALUES (?, ?, ?)",
        (category, total, correct),
    )
    attempt_id = cur.lastrowid
    for a in answers:
        db.execute(
            "INSERT INTO answers (attempt_id, question_id, chosen, is_correct) VALUES (?, ?, ?, ?)",
            (attempt_id, a["question_id"], a["chosen"], 1 if a["is_correct"] else 0),
        )
    db.commit()
    return attempt_id


def recent_attempts(limit=10):
    """최근 회차 기록을 최신순으로 최대 limit개 돌려준다."""
    return get_db().execute(
        "SELECT id, created_at, category, total, correct FROM attempts"
        " ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()


def category_stats():
    """분류별로 푼 문제 수와 맞힌 수를 돌려준다."""
    return get_db().execute(
        "SELECT q.category AS category, COUNT(*) AS solved, SUM(a.is_correct) AS correct"
        " FROM answers a JOIN questions q ON q.id = a.question_id"
        " GROUP BY q.category"
    ).fetchall()


def weakest_questions(limit=5):
    """정답률이 낮은 문제부터 최대 limit개 돌려준다. 정답률이 같으면 많이 푼 문제가 먼저."""
    return get_db().execute(
        "SELECT q.id AS id, q.situation AS situation,"
        " COUNT(*) AS solved, SUM(a.is_correct) AS correct"
        " FROM answers a JOIN questions q ON q.id = a.question_id"
        " GROUP BY q.id"
        " ORDER BY SUM(a.is_correct) * 1.0 / COUNT(*) ASC, COUNT(*) DESC, q.id ASC"
        " LIMIT ?",
        (limit,),
    ).fetchall()


def init_app(app):
    """앱에 DB 연결 정리 함수를 등록하고, 시작할 때 DB를 준비한다."""
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
