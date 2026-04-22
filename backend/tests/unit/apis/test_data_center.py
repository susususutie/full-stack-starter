from unittest.mock import patch

from app import create_app
from app.extensions.db import db
from app.models.data_center import DataCenter
from config.setting import DevelopConfig


def test_create_center_route_returns_success_response(client):
    expected = {
        "id": 1,
        "name": "生产中心",
        "description": "主生产数据中心",
        "address": "上海",
        "is_default": False,
    }
    with patch(
        "app.apis.data_center.view.CenterService.create_center",
        return_value=expected,
    ) as mocked:
        response = client.post(
            "/data_center",
            json={
                "name": "生产中心",
                "description": "主生产数据中心",
                "address": "上海",
            },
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
            "address": "上海",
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
        response = client.get("/data_center?page=2&per_page=5&name=生产")

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once()
    args = mocked.call_args.args[0]
    assert args["page"] == 2
    assert args["per_page"] == 5
    assert args["name"] == "生产"


def test_detail_route_returns_success_response(client):
    expected = {
        "id": 1,
        "name": "生产中心",
        "description": None,
        "address": None,
        "is_default": False,
    }
    with patch(
        "app.apis.data_center.view.CenterService.get_center_detail",
        return_value=expected,
    ):
        response = client.get("/data_center/1")

    assert response.status_code == 200
    assert response.json["result"] == expected


def test_develop_app_auto_creates_tables(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'develop.db'}"
    monkeypatch.setattr(DevelopConfig, "SQLALCHEMY_DATABASE_URI", database_url)

    flask_app = create_app("develop")

    with flask_app.app_context():
        assert db.session.query(DataCenter).count() == 0
        db.drop_all()
