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
        return redirect(url_for("quiz"))

    @app.route("/quiz", methods=["GET", "POST"])
    def quiz():
        question_ids = session.get("question_ids")
        if not question_ids:
            return redirect(url_for("index"))

        if request.method == "POST":
            # 이번 단계에서는 채점하지 않고 다음 문제로만 넘어간다
            session["index"] = session.get("index", 0) + 1
            return redirect(url_for("quiz"))

        index = session.get("index", 0)
        total = len(question_ids)
        if index >= total:
            return render_template("quiz.html", finished=True, total=total)

        question = db.get_question(question_ids[index])
        options = [question["option1"], question["option2"], question["option3"], question["option4"]]
        return render_template(
            "quiz.html",
            finished=False,
            number=index + 1,
            total=total,
            question=question,
            options=options,
        )

    return app
