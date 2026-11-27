import os

from flask import Flask

import db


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
        return f"문제 {db.count_questions()}개 준비됨"

    return app
