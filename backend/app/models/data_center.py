from datetime import datetime

from sqlalchemy import BigInteger, Integer

from app.common.constants import DEFAULT_DATA_CENTER_COLOR
from app.extensions.db import db


class DataCenter(db.Model):
    __tablename__ = "data_center"

    id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    name = db.Column(db.String(64), nullable=False, index=True)
    description = db.Column(db.String(255))
    address = db.Column(db.String(255))
    address_province_code = db.Column(db.String(16))
    address_province = db.Column(db.String(32))
    address_city_code = db.Column(db.String(16))
    address_city = db.Column(db.String(32))
    address_district_code = db.Column(db.String(16))
    address_district = db.Column(db.String(32))
    address_detail = db.Column(db.String(255))
    is_default = db.Column(db.Boolean, default=False, nullable=False)
    color = db.Column(
        db.String(20), default=DEFAULT_DATA_CENTER_COLOR, nullable=False
    )
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    __table_args__ = (
        db.Index(
            "uq_data_center_name_active",
            "name",
            unique=True,
            sqlite_where=db.text("is_deleted = 0"),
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

    def soft_delete(self):
        self.is_deleted = True
        return self
