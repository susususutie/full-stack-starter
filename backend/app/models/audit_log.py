from datetime import UTC, datetime

from sqlalchemy import BigInteger, Integer

from app.extensions.db import db
from app.models.base import BaseModel


class AuditLog(BaseModel):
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

    @staticmethod
    def log(action_type: str, resource_type: str, resource_id: int, content: str):
        AuditLog.create(
            {
                "action_type": action_type,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "content": content,
            }
        )

