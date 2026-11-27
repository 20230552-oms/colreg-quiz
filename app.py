import os

from flask import Flask, redirect, render_template, request, session, url_for

import db

# 시작 화면에서 고를 수 있는 분류
CATEGORIES = ["전체", "등화", "형상물"]


def create_app(test_config=None):
    """앱 팩토리: 설정을 읽고 DB를 준비한 뒤 앱을 돌려준다."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "quiz.db"),
    )
    if test_config is not None:
        # 테스트에서는 임시 DB 경로 등을 넘겨받아 덮어쓴다
        app.config.update(test_config)

    # instance 폴더가 없으면 만든다 (DB 파일 위치)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    @app.route("/")
    def index():
        return render_template("index.html", categories=CATEGORIES)

    @app.route("/start", methods=["POST"])
    def start():
        category = request.form.get("category", "전체")
        if category not in CATEGORIES:
            category = "전체"
        # 뽑은 문제 id 목록과 현재 문제 번호를 세션에 저장한다
        session["category"] = category
        session["question_ids"] = db.pick_question_ids(category, 10)
        session["index"] = 0
        # 문제마다 {question_id, chosen, is_correct}를 순서대로 쌓는다 (결과 화면에서 사용)
        session["answers"] = []
        # 결과를 DB에 저장했는지 표시 (새 퀴즈마다 초기화)
        session.pop("attempt_id", None)
        return redirect(url_for("quiz"))

    @app.route("/quiz", methods=["GET", "POST"])
    def quiz():
        question_ids = session.get("question_ids")
        if not question_ids:
            return redirect(url_for("index"))

        index = session.get("index", 0)
        total = len(question_ids)
        if index >= total:
            return redirect(url_for("result"))

        question = db.get_question(question_ids[index])
        answers = session.get("answers", [])
        # 현재 문제에 이미 답했는지 (새로고침·재제출 시 중복 기록 방지)
        answered = len(answers) > index
        error = None

        if request.method == "POST" and not answered:
            choice = request.form.get("choice", "")
            if choice not in ("1", "2", "3", "4"):
                error = "보기를 하나 골라 주세요"
            else:
                chosen = int(choice)
                answers.append({
                    "question_id": question["id"],
                    "chosen": chosen,
                    "is_correct": chosen == question["answer"],
                })
                session["answers"] = answers
                answered = True

        options = [question["option1"], question["option2"], question["option3"], question["option4"]]
        return render_template(
            "quiz.html",
            number=index + 1,
            total=total,
            question=question,
            options=options,
            error=error,
            result=answers[index] if answered else None,
        )

    @app.route("/next", methods=["POST"])
    def next_question():
        # 현재 문제에 답한 경우에만 다음 문제로 넘어간다
        index = session.get("index", 0)
        if len(session.get("answers", [])) > index:
            session["index"] = index + 1
        return redirect(url_for("quiz"))

    @app.route("/result")
    def result():
        question_ids = session.get("question_ids")
        answers = session.get("answers", [])
        # 모든 문제에 답하지 않았으면 결과를 보여 주지 않는다
        if not question_ids or len(answers) < len(question_ids):
            return redirect(url_for("index"))

        total = len(answers)
        correct = sum(1 for a in answers if a["is_correct"])
        rate = round(correct * 100 / total)

        # 한 번만 저장: 이미 저장했으면 세션의 attempt_id가 있으므로 건너뛴다
        if "attempt_id" not in session:
            session["attempt_id"] = db.save_attempt(session["category"], total, correct, answers)

        # 틀린 문제 목록: 상황 설명, 내가 고른 답, 정답
        wrong_list = []
        for a in answers:
            if a["is_correct"]:
                continue
            q = db.get_question(a["question_id"])
            options = [q["option1"], q["option2"], q["option3"], q["option4"]]
            wrong_list.append({
                "situation": q["situation"],
                "chosen": f"{a['chosen']}. {options[a['chosen'] - 1]}",
                "answer": f"{q['answer']}. {options[q['answer'] - 1]}",
            })

        return render_template(
            "result.html",
            category=session["category"],
            total=total,
            correct=correct,
            rate=rate,
            wrong_list=wrong_list,
        )

    @app.route("/stats")
    def stats():
        # 최근 기록 10개: 날짜는 분 단위까지만 보여 준다 (예: 2026-11-28 14:05)
        recent = [
            {
                "date": row["created_at"][:16],
                "category": row["category"],
                "score": f"{row['correct']}/{row['total']}",
                "rate": percent(row["correct"], row["total"]),
            }
            for row in db.recent_attempts(10)
        ]

        # 분류별 정답률: 기록이 없는 분류도 0으로 보여 준다
        by_category = {row["category"]: row for row in db.category_stats()}
        categories = []
        for name in ("등화", "형상물"):
            row = by_category.get(name)
            solved = row["solved"] if row else 0
            correct = row["correct"] if row else 0
            categories.append({
                "name": name,
                "solved": solved,
                "correct": correct,
                "rate": percent(correct, solved),
            })

        # 정답률 낮은 문제 5개: 상황 설명은 앞 30자만 보여 준다
        weakest = []
        for row in db.weakest_questions(5):
            situation = row["situation"]
            if len(situation) > 30:
                situation = situation[:30] + "…"
            weakest.append({
                "situation": situation,
                "solved": row["solved"],
                "rate": percent(row["correct"], row["solved"]),
            })

        return render_template(
            "stats.html",
            recent=recent,
            categories=categories,
            weakest=weakest,
        )

    return app


def percent(correct, total):
    """정답률(%)을 정수로 돌려준다. 푼 문제가 없으면 None."""
    if total == 0:
        return None
    return round(correct * 100 / total)
