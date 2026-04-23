import os

from flask import Flask
from flask_restx import Api
from sqlalchemy import inspect, text

from app.apis import register_namespaces
from app.common.constants import DEFAULT_DATA_CENTER_COLOR
from app.common.exception.base import BaseAPIException
from app.extensions.db import db
from app.models.data_center import DataCenter  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401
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
        _ensure_data_center_columns()
        _ensure_default_data_centers()
        _ensure_default_admin_user()


def _ensure_default_data_centers():
    """确保默认数据中心存在"""
    defaults = [
        {
            "name": "开发中心",
            "description": "开发测试环境数据中心",
            "address": "",
            "color": DEFAULT_DATA_CENTER_COLOR,
        },
        {
            "name": "生产中心",
            "description": "生产环境数据中心",
            "address": "",
            "color": DEFAULT_DATA_CENTER_COLOR,
        },
    ]
    for data in defaults:
        existing = DataCenter.query.filter_by(
            name=data["name"], is_deleted=False
        ).first()
        if not existing:
            dc = DataCenter(**data)
            db.session.add(dc)
    if defaults:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()


def _ensure_data_center_columns():
    inspector = inspect(db.engine)
    if "data_center" not in inspector.get_table_names():
        return

    existing_columns = {
        column["name"] for column in inspector.get_columns("data_center")
    }
    required_columns = {
        "address_province_code": "VARCHAR(16)",
        "address_province": "VARCHAR(32)",
        "address_city_code": "VARCHAR(16)",
        "address_city": "VARCHAR(32)",
        "address_district_code": "VARCHAR(16)",
        "address_district": "VARCHAR(32)",
        "address_detail": "VARCHAR(255)",
        "color": f"VARCHAR(20) DEFAULT '{DEFAULT_DATA_CENTER_COLOR}'",
    }

    missing_columns = {
        name: column_type
        for name, column_type in required_columns.items()
        if name not in existing_columns
    }
    with db.engine.begin() as connection:
        for column_name, column_type in missing_columns.items():
            connection.execute(
                text(
                    f"ALTER TABLE data_center ADD COLUMN {column_name} {column_type}"
                )
            )
        if "color" in existing_columns or "color" in missing_columns:
            connection.execute(
                text(
                    "UPDATE data_center SET color = :default_color "
                    "WHERE color IS NULL OR TRIM(color) = ''"
                ),
                {"default_color": DEFAULT_DATA_CENTER_COLOR},
            )


def _ensure_default_admin_user():
    """确保默认管理员用户存在"""
    admin_user = User.query.filter(User.username == "admin").first()
    if not admin_user:
        user = User.create({
            "username": "admin",
            "email": "admin@example.com",
            "role": UserRole.ADMIN,
        })
        user.set_password("admin123")
        db.session.add(user)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
