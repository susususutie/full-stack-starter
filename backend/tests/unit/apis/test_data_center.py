import sqlite3
from unittest.mock import patch

from app import create_app
from app.common.constant import DEFAULT_DATA_CENTER_COLOR
from app.extensions.db import db
from app.models.data_center import DataCenter
from app.models.user import User, UserRole
from config.setting import DevelopConfig
from sqlalchemy import text


def _auth_headers(client):
    user = User.create(
        {
            "username": "api_tester",
            "email": "api_tester@example.com",
            "role": UserRole.ADMIN,
        }
    )
    user.set_password("admin123456")
    db.session.commit()

    response = client.post(
        "/api/auth/login",
        json={"username": "api_tester", "password": "admin123456"},
    )
    token = response.json["result"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_center_route_returns_success_response(client):
    expected = {
        "id": 1,
        "name": "生产中心",
        "description": "主生产数据中心",
        "address": {
            "provinceCode": "310000",
            "provinceName": "上海市",
            "cityCode": "310100",
            "cityName": "上海市",
            "districtCode": "310115",
            "districtName": "浦东新区",
        },
        "isDefault": False,
    }
    with patch(
        "app.apis.data_center.view.CenterService.create_center",
        return_value=expected,
    ) as mocked:
        response = client.post(
            "/api/data_center",
            json={
                "name": "生产中心",
                "description": "主生产数据中心",
                "address": {
                    "provinceCode": "310000",
                    "cityCode": "310100",
                    "districtCode": "310115",
                },
            },
            headers=_auth_headers(client),
        )

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once_with(
        {
            "name": "生产中心",
            "description": "主生产数据中心",
            "address": {
                "provinceCode": "310000",
                "cityCode": "310100",
                "districtCode": "310115",
            },
        }
    )


def test_page_route_passes_query_args_to_service(client):
    expected = {
        "items": [],
        "total": 0,
        "page": 2,
        "per_page": 5,
    }
    with patch(
        "app.apis.data_center.view.CenterService.get_center_page",
        return_value=expected,
    ) as mocked:
        response = client.get(
            "/api/data_center?page=2&per_page=5&name=生产",
            headers=_auth_headers(client),
        )

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once()
    args = mocked.call_args.args[0]
    assert args["page"] == 2
    assert args["perPage"] == 5
    assert args["name"] == "生产"


def test_detail_route_returns_success_response(client):
    expected = {
        "id": 1,
        "name": "生产中心",
        "description": None,
        "address": None,
        "isDefault": False,
    }
    with patch(
        "app.apis.data_center.view.CenterService.get_center_detail",
        return_value=expected,
    ):
        response = client.get("/api/data_center/1", headers=_auth_headers(client))

    assert response.status_code == 200
    assert response.json["result"] == expected


def test_region_options_route_returns_success_response(client):
    expected = [{"code": "310000", "name": "上海市", "children": []}]
    with patch(
        "app.apis.data_center.view.CenterService.get_region_options",
        return_value=expected,
    ) as mocked:
        response = client.get("/api/data_center/regions", headers=_auth_headers(client))

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": {"items": expected},
    }
    mocked.assert_called_once_with()


def test_update_center_route_returns_success_response(client):
    expected = {
        "id": 1,
        "name": "更新后的名称",
        "description": "更新后的描述",
        "address": None,
        "isDefault": True,
    }
    with patch(
        "app.apis.data_center.view.CenterService.update_center",
        return_value=expected,
    ) as mocked:
        response = client.put(
            "/api/data_center/1",
            json={
                "name": "更新后的名称",
                "description": "更新后的描述",
                "is_default": True,
            },
            headers=_auth_headers(client),
        )

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once_with(
        1,
        {
            "name": "更新后的名称",
            "description": "更新后的描述",
            "is_default": True,
        },
    )


def test_delete_center_route_returns_success_response(client):
    expected = {"id": 1, "deleted": True}
    with patch(
        "app.apis.data_center.view.CenterService.delete_center",
        return_value=expected,
    ) as mocked:
        response = client.delete("/api/data_center/1", headers=_auth_headers(client))

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once_with(1)


def test_develop_app_auto_creates_tables(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'develop.db'}"
    monkeypatch.setattr(DevelopConfig, "SQLALCHEMY_DATABASE_URI", database_url)

    flask_app = create_app("develop")

    with flask_app.app_context():
        assert db.session.query(DataCenter).count() == 2
        db.drop_all()


def test_develop_app_auto_adds_legacy_data_center_columns(tmp_path, monkeypatch):
    db_path = tmp_path / "legacy.db"
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE data_center (
                id INTEGER NOT NULL PRIMARY KEY,
                name VARCHAR(64) NOT NULL,
                description VARCHAR(255),
                address VARCHAR(255),
                is_default BOOLEAN NOT NULL,
                is_deleted BOOLEAN NOT NULL,
                created_at DATETIME NOT NULL,
                updated_at DATETIME NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO data_center
            (id, name, description, address, is_default, is_deleted, created_at, updated_at)
            VALUES
            (1, '旧数据中心', 'legacy', 'old address', 0, 0, '2026-01-01 00:00:00', '2026-01-01 00:00:00')
            """
        )
        connection.commit()
    finally:
        connection.close()

    database_url = f"sqlite:///{db_path}"
    monkeypatch.setattr(DevelopConfig, "SQLALCHEMY_DATABASE_URI", database_url)

    flask_app = create_app("develop")

    with flask_app.app_context():
        columns = {
            row["name"]
            for row in db.session.execute(
                text("PRAGMA table_info(data_center)")
            ).mappings()
        }
        assert {
            "address_province_code",
            "address_province",
            "address_city_code",
            "address_city",
            "address_district_code",
            "address_district",
            "color",
        }.issubset(columns)
        color = db.session.execute(
            text("SELECT color FROM data_center WHERE id = 1")
        ).scalar_one()
        assert color == DEFAULT_DATA_CENTER_COLOR


def test_develop_app_auto_creates_three_bootstrap_users(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'bootstrap.db'}"
    monkeypatch.setattr(DevelopConfig, "SQLALCHEMY_DATABASE_URI", database_url)

    flask_app = create_app("develop")

    with flask_app.app_context():
        usernames = {
            row.username
            for row in User.query.filter(
                User.username.in_(["admin", "user_a", "user_b"])
            ).all()
        }
        assert usernames == {"admin", "user_a", "user_b"}
        db.drop_all()
