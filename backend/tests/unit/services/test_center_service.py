import pytest

from app.common.exception.base import OperationFailed, ParamsError
from app.extensions.db import db
from app.models.audit_log import AuditLog
from app.models.data_center import DataCenter
from app.services.data_center.center_service import CenterService


def test_create_center_success(app):
    result = CenterService.create_center(
        {
            "name": "生产中心",
            "description": "主生产数据中心",
            "address": "上海",
        }
    )

    assert result["id"] is not None
    assert result["name"] == "生产中心"
    assert result["is_default"] is False
    assert AuditLog.query.filter_by(action_type="create").count() == 1


def test_create_center_duplicate_name_failed(app):
    CenterService.create_center({"name": "生产中心"})

    with pytest.raises(ParamsError, match="数据中心名称已存在"):
        CenterService.create_center({"name": "生产中心"})


def test_get_center_page_success(app):
    CenterService.create_center({"name": "生产中心"})
    CenterService.create_center({"name": "灾备中心"})

    result = CenterService.get_center_page(
        {"page": 1, "per_page": 10, "name": "生产"}
    )

    assert result["total"] == 1
    assert result["items"][0]["name"] == "生产中心"


def test_get_center_detail_success(app):
    created = CenterService.create_center({"name": "生产中心"})

    result = CenterService.get_center_detail(created["id"])

    assert result["name"] == "生产中心"


def test_get_missing_center_detail_failed(app):
    with pytest.raises(ParamsError, match="数据中心不存在"):
        CenterService.get_center_detail(999)


def test_update_center_success(app):
    created = CenterService.create_center({"name": "生产中心"})

    result = CenterService.update_center(
        created["id"],
        {
            "name": "生产中心A",
            "address": "北京",
        },
    )

    assert result["name"] == "生产中心A"
    assert result["address"] == "北京"
    assert AuditLog.query.filter_by(action_type="update").count() == 1


def test_update_center_duplicate_name_failed(app):
    first = CenterService.create_center({"name": "生产中心"})
    CenterService.create_center({"name": "灾备中心"})

    with pytest.raises(ParamsError, match="数据中心名称已存在"):
        CenterService.update_center(first["id"], {"name": "灾备中心"})


def test_default_center_cannot_delete(app):
    center = DataCenter.create({"name": "默认中心", "is_default": True})
    db.session.commit()

    with pytest.raises(OperationFailed, match="默认数据中心不能删除"):
        CenterService.delete_center(center.id)


def test_normal_center_soft_delete_success(app):
    created = CenterService.create_center({"name": "生产中心"})

    result = CenterService.delete_center(created["id"])
    center = db.session.get(DataCenter, created["id"])

    assert result == {}
    assert center.is_deleted is True
    assert AuditLog.query.filter_by(action_type="delete").count() == 1


def test_deleted_center_not_returned_in_page(app):
    created = CenterService.create_center({"name": "生产中心"})
    CenterService.delete_center(created["id"])

    result = CenterService.get_center_page({"page": 1, "per_page": 10})

    assert result["total"] == 0
    assert result["items"] == []


def test_create_update_delete_write_audit_log(app):
    created = CenterService.create_center({"name": "生产中心"})
    CenterService.update_center(created["id"], {"address": "上海"})
    CenterService.delete_center(created["id"])

    actions = [log.action_type for log in AuditLog.query.order_by(AuditLog.id)]
    assert actions == ["create", "update", "delete"]


def test_get_delete_info(app):
    created = CenterService.create_center({"name": "生产中心"})

    result = CenterService.get_delete_info(created["id"])

    assert result == {
        "can_delete": True,
        "reason": "",
    }
