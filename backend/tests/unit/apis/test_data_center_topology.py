from importlib import import_module
from unittest.mock import patch

from app.common.exception import ParamError

topology_api = import_module("app.apis.data_center.view")


def test_topology_graph_route_returns_success_response(client):
    expected = {
        "nodes": [{"id": 1, "name": "生产中心", "address": None, "color": "#1677ff"}],
        "edges": [],
    }

    with patch.object(
        topology_api.TopologyService,
        "get_topology_graph",
        return_value=expected,
    ) as mocked:
        response = client.get("/api/data_center/topology")

    assert response.status_code == 200
    assert response.json == {
        "code": 100000,
        "message": "成功",
        "result": expected,
    }
    mocked.assert_called_once_with()


def test_topology_relation_list_route_returns_success_response(client):
    expected = [
        {
            "id": 1,
            "sourceCenterId": 1,
            "targetCenterId": 2,
            "sourceCenterName": "生产中心",
            "targetCenterName": "灾备中心",
            "relationType": "backup",
            "description": "",
            "isActive": True,
            "createdAt": "2026-01-01T00:00:00",
        }
    ]

    with patch.object(
        topology_api.TopologyService,
        "get_relation_list",
        return_value=expected,
    ) as mocked:
        response = client.get("/api/data_center/topology/relations")

    assert response.status_code == 200
    assert response.json["result"] == {"items": expected}
    mocked.assert_called_once_with()


def test_create_topology_relation_route_passes_payload_to_service(client):
    payload = {
        "sourceCenterId": 1,
        "targetCenterId": 2,
        "description": "异地备份",
    }
    expected = {
        "id": 1,
        **payload,
        "relationType": "backup",
        "isActive": True,
        "createdAt": "2026-01-01T00:00:00",
    }

    with patch.object(
        topology_api.TopologyService,
        "create_relation",
        return_value=expected,
    ) as mocked:
        response = client.post("/api/data_center/topology/relations", json=payload)

    assert response.status_code == 200
    assert response.json["result"] == expected
    mocked.assert_called_once_with(payload)


def test_missing_topology_relation_detail_returns_business_error(client):
    with patch.object(
        topology_api.TopologyService,
        "get_relation_detail",
        side_effect=ParamError(message="拓扑关系不存在"),
    ) as mocked:
        response = client.get("/api/data_center/topology/relations/999")

    assert response.status_code == 200
    assert response.json == {
        "code": 400,
        "message": "拓扑关系不存在",
        "result": {},
    }
    mocked.assert_called_once_with(999)
