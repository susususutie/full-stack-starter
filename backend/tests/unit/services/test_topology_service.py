import pytest

from app.common.exception import ParamError
from app.extensions.db import db
from app.models.audit_log import AuditLog
from app.models.data_center import DataCenter
from app.services.data_center.topology_service import TopologyService


def _create_center(name, **kwargs):
    center = DataCenter.create({"name": name, **kwargs})
    db.session.commit()
    return center


def test_create_relation_success(app):
    source_center = _create_center("生产中心")
    target_center = _create_center("灾备中心")

    result = TopologyService.create_relation(
        {
            "sourceCenterId": source_center.id,
            "targetCenterId": target_center.id,
            "description": "异地备份",
        }
    )

    assert result["sourceCenterId"] == source_center.id
    assert result["targetCenterId"] == target_center.id
    assert result["relationType"] == "backup"
    assert result["description"] == "异地备份"
    assert result["isActive"] is True
    assert AuditLog.query.filter_by(resource_type="data_center_topology").count() == 1


def test_create_relation_rejects_same_center(app):
    center = _create_center("生产中心")

    with pytest.raises(ParamError, match="源端和目标端不能选择相同的数据中心"):
        TopologyService.create_relation(
            {
                "sourceCenterId": center.id,
                "targetCenterId": center.id,
            }
        )


def test_create_relation_rejects_reverse_duplicate(app):
    source_center = _create_center("生产中心")
    target_center = _create_center("灾备中心")
    TopologyService.create_relation(
        {
            "sourceCenterId": source_center.id,
            "targetCenterId": target_center.id,
        }
    )

    with pytest.raises(ParamError, match="该拓扑关系已存在"):
        TopologyService.create_relation(
            {
                "sourceCenterId": target_center.id,
                "targetCenterId": source_center.id,
            }
        )


def test_get_topology_graph_returns_active_edges_only(app):
    source_center = _create_center(
        "生产中心",
        address_province="上海市",
        color="#1677ff",
    )
    target_center = _create_center(
        "灾备中心",
        address_province="北京市",
        color="#52c41a",
    )
    active = TopologyService.create_relation(
        {
            "sourceCenterId": source_center.id,
            "targetCenterId": target_center.id,
        }
    )
    TopologyService.update_relation(active["id"], {"isActive": False})

    result = TopologyService.get_topology_graph()

    assert [node["name"] for node in result["nodes"]] == ["生产中心", "灾备中心"]
    assert result["edges"] == []


def test_update_and_delete_relation(app):
    source_center = _create_center("生产中心")
    target_center = _create_center("灾备中心")
    created = TopologyService.create_relation(
        {
            "sourceCenterId": source_center.id,
            "targetCenterId": target_center.id,
        }
    )

    updated = TopologyService.update_relation(
        created["id"],
        {
            "description": "更新说明",
            "isActive": False,
        },
    )
    deleted = TopologyService.delete_relation(created["id"])

    assert updated["description"] == "更新说明"
    assert updated["isActive"] is False
    assert deleted == {}
    assert TopologyService.get_relation_list() == []
