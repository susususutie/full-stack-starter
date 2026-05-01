from datetime import UTC, datetime

from sqlalchemy import BigInteger, Integer

from app.extensions.db import db


class AuditLog(db.Model):
    __tablename__ = "audit_log"

    id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    action_type = db.Column(db.String(32), nullable=False)
    resource_type = db.Column(db.String(64), nullable=False)
    resource_id = db.Column(db.BigInteger, nullable=True)
    content = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(UTC), nullable=False
    )

    @classmethod
    def create(cls, data: dict):
        obj = cls(**data)
        db.session.add(obj)
        return obj
