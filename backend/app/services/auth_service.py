import jwt
from datetime import datetime, timedelta

from app.common.exception.base import OperationFailed, ParamsError
from app.extensions.db import db, db_commit, db_flush
from app.models.user import User
from config.setting import BaseConfig


class AuthService:
    @staticmethod
    def register(data: dict) -> dict:
        username = (data.get("username") or "").strip()
        password = data.get("password", "")
        email = (data.get("email") or "").strip()
        role = data.get("role", "user")

        if not username:
            raise ParamsError(message="用户名不能为空")
        if not password or len(password) < 6:
            raise ParamsError(message="密码至少6位")
        if not email:
            raise ParamsError(message="邮箱不能为空")

        AuthService._check_username_duplicate(username)
        AuthService._check_email_duplicate(email)

        user = User.create({
            "username": username,
            "email": email,
            "role": role,
        })
        user.set_password(password)
        db_flush("创建用户失败")
        db_commit()

        return AuthService._generate_tokens(user)

    @staticmethod
    def login(data: dict) -> dict:
        username = (data.get("username") or "").strip()
        password = data.get("password", "")

        if not username or not password:
            raise ParamsError(message="用户名和密码不能为空")

        user = User.query.filter(
            User.username == username,
            User.is_active.is_(True)
        ).first()

        if not user or not user.check_password(password):
            raise ParamsError(message="用户名或密码错误")

        return AuthService._generate_tokens(user)

    @staticmethod
    def refresh(refresh_token: str) -> dict:
        try:
            payload = jwt.decode(
                refresh_token,
                BaseConfig.JWT_SECRET_KEY,
                algorithms=[BaseConfig.JWT_ALGORITHM]
            )
        except jwt.ExpiredSignatureError:
            raise OperationFailed(message="Refresh token已过期")
        except jwt.InvalidTokenError:
            raise OperationFailed(message="无效的Refresh token")

        user_id = payload.get("user_id")
        token_type = payload.get("type")

        if token_type != "refresh":
            raise OperationFailed(message="无效的Token类型")

        user = User.query.filter(
            User.id == user_id,
            User.is_active.is_(True)
        ).first()

        if not user:
            raise OperationFailed(message="用户不存在或已禁用")

        return AuthService._generate_tokens(user)

    @staticmethod
    def get_current_user(token: str) -> User:
        try:
            payload = jwt.decode(
                token,
                BaseConfig.JWT_SECRET_KEY,
                algorithms=[BaseConfig.JWT_ALGORITHM]
            )
        except jwt.ExpiredSignatureError:
            raise OperationFailed(message="Token已过期")
        except jwt.InvalidTokenError:
            raise OperationFailed(message="无效的Token")

        token_type = payload.get("type")
        if token_type != "access":
            raise OperationFailed(message="无效的Token类型")

        user_id = payload.get("user_id")
        user = User.query.filter(
            User.id == user_id,
            User.is_active.is_(True)
        ).first()

        if not user:
            raise OperationFailed(message="用户不存在或已禁用")

        return user

    @staticmethod
    def _generate_tokens(user: User) -> dict:
        now = datetime.utcnow()
        access_expires = now + timedelta(seconds=BaseConfig.JWT_ACCESS_TOKEN_EXPIRES)
        refresh_expires = now + timedelta(seconds=BaseConfig.JWT_REFRESH_TOKEN_EXPIRES)

        access_payload = {
            "user_id": user.id,
            "username": user.username,
            "role": user.role,
            "type": "access",
            "exp": access_expires,
            "iat": now,
        }
        refresh_payload = {
            "user_id": user.id,
            "type": "refresh",
            "exp": refresh_expires,
            "iat": now,
        }

        return {
            "access_token": jwt.encode(
                access_payload,
                BaseConfig.JWT_SECRET_KEY,
                algorithm=BaseConfig.JWT_ALGORITHM
            ),
            "refresh_token": jwt.encode(
                refresh_payload,
                BaseConfig.JWT_SECRET_KEY,
                algorithm=BaseConfig.JWT_ALGORITHM
            ),
            "expires_in": BaseConfig.JWT_ACCESS_TOKEN_EXPIRES,
            "token_type": "Bearer",
            "user": user.serialize(),
        }

    @staticmethod
    def _check_username_duplicate(username: str):
        if User.query.filter(User.username == username).first():
            raise ParamsError(message="用户名已存在")

    @staticmethod
    def _check_email_duplicate(email: str):
        if User.query.filter(User.email == email).first():
            raise ParamsError(message="邮箱已被使用")