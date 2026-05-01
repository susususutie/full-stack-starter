import os

from flask import Flask
from sqlalchemy import inspect, text

from config.setting import config_map
from app.common.constant import DEFAULT_DATA_CENTER_COLOR
from app.common.exception import BaseAPIException
from app.extensions.db import db
from app.models.data_center import DataCenter
from app.models.user import User, UserRole


def create_app(config_name=None):
    app = Flask(__name__)
    selected_config = config_name or os.environ.get("FLASK_CONFIG", "develop")
    app.config.from_object(config_map[selected_config])

    app.json.ensure_ascii = False
    app.config["RESTX_JSON"] = {"ensure_ascii": False}

    db.init_app(app)

    from .apis import create_api_blueprint

    bp = create_api_blueprint()
    app.register_blueprint(bp, url_prefix="/api")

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
    with app.app_context():
        if app.config.get("AUTO_CREATE_TABLES"):
            db.create_all()
            _ensure_data_center_columns()
            _ensure_default_data_centers()
            _ensure_default_user()


def _ensure_default_data_centers():
    """确保默认数据中心存在"""
    defaults = [
        {
            "name": "开发中心",
            "description": "开发测试环境数据中心",
            "color": DEFAULT_DATA_CENTER_COLOR,
        },
        {
            "name": "生产中心",
            "description": "生产环境数据中心",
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


def _ensure_default_user():
    """确保开发环境默认用户存在"""
    defaults = [
        {
            "username": "admin",
            "email": "admin@example.com",
            "role": UserRole.ADMIN,
            "password": "admin123456",
        },
        {
            "username": "user_a",
            "email": "user_a@example.com",
            "role": UserRole.USER,
            "password": "user123456",
        },
        {
            "username": "user_b",
            "email": "user_b@example.com",
            "role": UserRole.USER,
            "password": "user123456",
        },
    ]
    for data in defaults:
        existing = User.query.filter_by(username=data["username"]).first()
        if existing:
            continue
        user = User(
            username=data["username"],
            email=data["email"],
            role=data["role"],
        )
        user.set_password(data["password"])
        db.session.add(user)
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
                text(f"ALTER TABLE data_center ADD COLUMN {column_name} {column_type}")
            )
        if "color" in existing_columns or "color" in missing_columns:
            connection.execute(
                text(
                    "UPDATE data_center SET color = :default_color "
                    "WHERE color IS NULL OR TRIM(color) = ''"
                ),
                {"default_color": DEFAULT_DATA_CENTER_COLOR},
            )
