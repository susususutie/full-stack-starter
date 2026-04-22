import os

from flask import Flask
from flask_restx import Api

from app.apis import register_namespaces
from app.common.exception.base import BaseAPIException
from app.extensions.db import db
from app import models  # noqa: F401
from config.setting import config_map


def create_app(config_name=None):
    app = Flask(__name__)
    selected_config = config_name or os.environ.get("FLASK_CONFIG", "develop")
    app.config.from_object(config_map[selected_config])

    db.init_app(app)

    api = Api(
        app,
        title="Data Center Management Lite",
        version="1.0",
        description="AIDRX backend learning project",
        doc="/swagger",
    )
    register_namespaces(api)
    register_error_handlers(app)
    ensure_database(app)

    return app


def register_error_handlers(app):
    @app.errorhandler(BaseAPIException)
    def handle_api_exception(error):
        return {
            "code": error.code,
            "message": error.message,
            "result": {},
        }, error.http_code

    @app.errorhandler(404)
    def handle_not_found(error):
        return {
            "code": 100001,
            "message": "接口不存在",
            "result": {},
        }, 404


def ensure_database(app):
    if not app.config.get("AUTO_CREATE_TABLES"):
        return
    with app.app_context():
        db.create_all()
