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
        return redirect(url_for("quiz"))

    @app.route("/quiz", methods=["GET", "POST"])
    def quiz():
        question_ids = session.get("question_ids")
        if not question_ids:
            return redirect(url_for("index"))

        index = session.get("index", 0)
        total = len(question_ids)
        if index >= total:
            return render_template("quiz.html", finished=True, total=total)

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
            finished=False,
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

    return app
