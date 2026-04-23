from app.common.exception.base import OperationFailed, ParamsError
from app.extensions.db import db, db_commit, db_flush
from app.models.user import User, UserRole


class UserService:
    @staticmethod
    def create_user(data: dict) -> dict:
        username = (data.get("username") or "").strip()
        password = data.get("password", "")
        email = (data.get("email") or "").strip()
        role = data.get("role", UserRole.USER)

        if not username:
            raise ParamsError(message="用户名不能为空")
        if not password or len(password) < 6:
            raise ParamsError(message="密码至少6位")
        if not email:
            raise ParamsError(message="邮箱不能为空")
        if role not in [UserRole.ADMIN, UserRole.USER]:
            raise ParamsError(message="无效的角色")

        UserService._check_username_duplicate(username)
        UserService._check_email_duplicate(email)

        user = User.create({
            "username": username,
            "email": email,
            "role": role,
        })
        user.set_password(password)
        db_flush("创建用户失败")
        db_commit()
        return user.serialize()

    @staticmethod
    def get_user_page(args: dict) -> dict:
        page = UserService._positive_int(args.get("page"), "page", default=1)
        per_page = UserService._positive_int(args.get("per_page"), "per_page", default=10)
        username = (args.get("username") or "").strip()

        query = User.query
        if username:
            query = query.filter(User.username.like(f"%{username}%"))

        pagination = query.order_by(User.id.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            "items": [user.serialize() for user in pagination.items],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
        }

    @staticmethod
    def get_user_detail(user_id: int) -> dict:
        user = UserService._get_existing_user(user_id)
        return user.serialize()

    @staticmethod
    def update_user(user_id: int, data: dict) -> dict:
        user = UserService._get_existing_user(user_id)

        clean_data = {}
        if "email" in data:
            email = data["email"].strip()
            if email and email != user.email:
                UserService._check_email_duplicate(email)
                clean_data["email"] = email
        if "role" in data:
            role = data["role"]
            if role in [UserRole.ADMIN, UserRole.USER]:
                clean_data["role"] = role
        if "is_active" in data:
            clean_data["is_active"] = bool(data["is_active"])
        if "password" in data:
            password = data["password"]
            if password and len(password) >= 6:
                user.set_password(password)

        if clean_data:
            user.update(clean_data)
            db_commit()

        return user.serialize()

    @staticmethod
    def delete_user(user_id: int) -> dict:
        user = UserService._get_existing_user(user_id)
        user.is_active = False
        db_commit()
        return {}

    @staticmethod
    def _get_existing_user(user_id: int) -> User:
        user = User.query.filter(User.id == user_id).first()
        if not user:
            raise ParamsError(message="用户不存在")
        return user

    @staticmethod
    def _check_username_duplicate(username: str, exclude_id: int = None):
        query = User.query.filter(User.username == username)
        if exclude_id is not None:
            query = query.filter(User.id != exclude_id)
        if query.first():
            raise ParamsError(message="用户名已存在")

    @staticmethod
    def _check_email_duplicate(email: str, exclude_id: int = None):
        query = User.query.filter(User.email == email)
        if exclude_id is not None:
            query = query.filter(User.id != exclude_id)
        if query.first():
            raise ParamsError(message="邮箱已被使用")

    @staticmethod
    def _positive_int(value, field_name: str, default: int) -> int:
        if value in (None, ""):
            return default
        try:
            number = int(value)
        except (TypeError, ValueError) as exc:
            raise ParamsError(message=f"{field_name}必须为正整数") from exc
        if number <= 0:
            raise ParamsError(message=f"{field_name}必须为正整数")
        return number