from datetime import UTC, datetime

from sqlalchemy import BigInteger, Integer

from app.extensions.db import db


class DataCenterTopology(db.Model):
    """数据中心拓扑关系模型"""

    __tablename__ = "data_center_topology"

    id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    # 源端数据中心
    center_a_id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        db.ForeignKey("data_center.id"),
        nullable=False,
    )
    # 目标端数据中心
    center_b_id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        db.ForeignKey("data_center.id"),
        nullable=False,
    )

    # 关系类型：backup（备份关系）
    relation_type = db.Column(db.String(32), default="backup", nullable=False)

    # 关系描述/备注
    description = db.Column(db.String(255))

    # 是否启用
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)

    # 关系
    center_a = db.relationship(
        "DataCenter",
        foreign_keys=[center_a_id],
        backref="topology_as_a",
    )
    center_b = db.relationship(
        "DataCenter",
        foreign_keys=[center_b_id],
        backref="topology_as_b",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "center_a_id",
            "center_b_id",
            name="uq_topology_pair",
        ),
        db.CheckConstraint(
            "center_a_id != center_b_id",
            name="ck_topology_different_centers",
        ),
    )

    @classmethod
    def create(cls, data: dict):
        obj = cls(**data)
        db.session.add(obj)
        return obj

    def update(self, data: dict):
        for key, value in data.items():
            setattr(self, key, value)
        return self

    def to_dict(self) -> dict:
        """转换为字典，统一使用 camelCase"""
        return {
            "id": self.id,
            "sourceCenterId": self.center_a_id,
            "targetCenterId": self.center_b_id,
            "relationType": self.relation_type,
            "description": self.description,
            "isActive": self.is_active,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }
