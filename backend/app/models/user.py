from datetime import datetime

from sqlalchemy import BigInteger, Boolean, Integer, String

import bcrypt

from app.extensions.db import db


class UserRole:
    ADMIN = "admin"
    USER = "user"


class User(db.Model):
    __tablename__ = "user"

    id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    username = db.Column(String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(String(128), nullable=False)
    email = db.Column(String(128), unique=True, nullable=False, index=True)
    role = db.Column(String(32), default=UserRole.USER, nullable=False)
    is_active = db.Column(Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    def set_password(self, password: str):
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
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

    def serialize(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }