from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from app.common.exception import ParamError
from app.extensions.db import db, db_commit, db_flush
from app.models.audit_log import AuditLog
from app.models.data_center import DataCenter
from app.models.data_center_topology import DataCenterTopology

_RESOURCE_TYPE = "data_center_topology"


class TopologyService:
    @staticmethod
    def get_topology_graph() -> dict:
        """获取拓扑图数据（节点 + 边）"""
        # 获取所有未删除的数据中心作为节点
        centers = DataCenter.query.filter(DataCenter.is_deleted.is_(False)).all()
        nodes = [
            {
                "id": center.id,
                "name": center.name,
                "address": TopologyService._serialize_address(center),
                "color": center.color,
            }
            for center in centers
        ]

        # 获取所有启用的拓扑关系作为边
        relations = DataCenterTopology.query.filter(
            DataCenterTopology.is_active.is_(True)
        ).all()
        edges = [
            {
                "id": relation.id,
                "source": relation.center_a_id,
                "target": relation.center_b_id,
                "relationType": relation.relation_type,
                "description": relation.description,
            }
            for relation in relations
        ]

        return {"nodes": nodes, "edges": edges}

    @staticmethod
    def create_relation(data: dict) -> dict:
        """创建拓扑关系"""
        source_center_id = data.get("sourceCenterId")
        target_center_id = data.get("targetCenterId")

        # 参数校验
        if not source_center_id or not target_center_id:
            raise ParamError(message="请选择源端和目标端数据中心")

        if source_center_id == target_center_id:
            raise ParamError(message="源端和目标端不能选择相同的数据中心")

        # 检查数据中心是否存在
        TopologyService._check_center_exists(source_center_id)
        TopologyService._check_center_exists(target_center_id)

        # 检查关系是否已存在（双向检查）
        existing = TopologyService._find_existing_relation(
            source_center_id,
            target_center_id,
        )
        if existing:
            raise ParamError(message="该拓扑关系已存在")

        # 创建关系
        relation = DataCenterTopology.create(
            {
                "center_a_id": source_center_id,
                "center_b_id": target_center_id,
                "relation_type": data.get("relationType", "backup"),
                "description": data.get("description") or "",
            }
        )
        db_flush("创建拓扑关系失败")

        # 记录审计日志
        source_center = db.session.get(DataCenter, source_center_id)
        target_center = db.session.get(DataCenter, target_center_id)
        AuditLog.log(
            "create", _RESOURCE_TYPE, relation.id,
            f"创建拓扑关系: {source_center.name} -> {target_center.name}",
        )
        db_commit()

        return relation.to_dict()

    @staticmethod
    def update_relation(relation_id: int, data: dict) -> dict:
        """更新拓扑关系"""
        relation = TopologyService._get_existing_relation(relation_id)

        # 更新字段
        if "description" in data:
            relation.update({"description": data["description"]})
        if "isActive" in data:
            relation.update({"is_active": data["isActive"]})

        AuditLog.log("update", _RESOURCE_TYPE, relation.id, f"更新拓扑关系: {relation.id}")
        db_commit()
        return relation.to_dict()

    @staticmethod
    def delete_relation(relation_id: int) -> dict:
        """删除拓扑关系"""
        relation = TopologyService._get_existing_relation(relation_id)
        AuditLog.log("delete", _RESOURCE_TYPE, relation.id, f"删除拓扑关系: {relation.id}")
        db.session.delete(relation)
        db_commit()
        return {}

    @staticmethod
    def get_relation_detail(relation_id: int) -> dict:
        """获取单条拓扑关系详情（直接查询，避免加载全部关系）"""
        relation = (
            DataCenterTopology.query.options(
                joinedload(DataCenterTopology.center_a),
                joinedload(DataCenterTopology.center_b),
            )
            .filter(DataCenterTopology.id == relation_id)
            .first()
        )
        if not relation:
            raise ParamError(message="拓扑关系不存在")
        return {
            **relation.to_dict(),
            "sourceCenterName": (
                relation.center_a.name if relation.center_a else "已删除"
            ),
            "targetCenterName": (
                relation.center_b.name if relation.center_b else "已删除"
            ),
        }

    @staticmethod
    def get_relation_list() -> list[dict]:
        """获取所有拓扑关系列表（使用 eager loading 避免 N+1 查询）"""
        relations = (
            DataCenterTopology.query.options(
                joinedload(DataCenterTopology.center_a),
                joinedload(DataCenterTopology.center_b),
            )
            .order_by(DataCenterTopology.id.desc())
            .all()
        )
        result = []
        for relation in relations:
            result.append(
                {
                    **relation.to_dict(),
                    "sourceCenterName": (
                        relation.center_a.name if relation.center_a else "已删除"
                    ),
                    "targetCenterName": (
                        relation.center_b.name if relation.center_b else "已删除"
                    ),
                }
            )
        return result

    @staticmethod
    def _get_existing_relation(relation_id: int) -> DataCenterTopology:
        """获取已存在的拓扑关系"""
        relation = db.session.get(DataCenterTopology, relation_id)
        if not relation:
            raise ParamError(message="拓扑关系不存在")
        return relation

    @staticmethod
    def _check_center_exists(center_id: int):
        """检查数据中心是否存在"""
        center = DataCenter.query.filter(
            DataCenter.id == center_id,
            DataCenter.is_deleted.is_(False),
        ).first()
        if not center:
            raise ParamError(message="数据中心不存在")

    @staticmethod
    def _find_existing_relation(center_a_id: int, center_b_id: int):
        """查找已存在的拓扑关系（双向）"""
        return DataCenterTopology.query.filter(
            (
                (DataCenterTopology.center_a_id == center_a_id)
                & (DataCenterTopology.center_b_id == center_b_id)
            )
            | (
                (DataCenterTopology.center_a_id == center_b_id)
                & (DataCenterTopology.center_b_id == center_a_id)
            )
        ).first()

    @staticmethod
    def _serialize_address(center: DataCenter) -> str | None:
        """序列化地址"""
        parts = [
            center.address_province,
            center.address_city,
            center.address_district,
        ]
        region = "".join(part for part in parts if part)
        if not region:
            return None
        detail = center.address_detail or ""
        return region + detail if detail else region

