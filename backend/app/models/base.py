from app.extensions.db import db


class BaseModel(db.Model):
    """所有 Model 的基类，提供通用的 create / update 方法"""

    __abstract__ = True

    @classmethod
    def create(cls, data: dict):
        obj = cls(**data)
        db.session.add(obj)
        return obj

    def update(self, data: dict):
        for key, value in data.items():
            setattr(self, key, value)
        return self
