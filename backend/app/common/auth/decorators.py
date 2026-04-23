from functools import wraps

from flask import request, g

from app.common.exception.base import OperationFailed
from app.services.auth_service import AuthService


def require_auth(perm=None):
    """
    Decorator to protect API endpoints with JWT authentication.

    Usage:
        @require_auth()
        def get(self):
            user = g.current_user
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")

            if not auth_header:
                raise OperationFailed(message="未提供认证令牌")

            parts = auth_header.split()
            if len(parts) != 2 or parts[0].lower() != "bearer":
                raise OperationFailed(message="无效的认证格式，请使用 Bearer token")

            token = parts[1]
            user = AuthService.get_current_user(token)

            g.current_user = user

            return func(*args, **kwargs)

        return wrapper
    return decorator


def require_role(*roles):
    """
    Decorator to require specific roles.
    Must be used AFTER @require_auth.

    Usage:
        @require_auth()
        @require_role("admin")
        def delete(self):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = getattr(g, 'current_user', None)
            if not user:
                raise OperationFailed(message="未认证")
            if user.role not in roles:
                raise OperationFailed(message="权限不足")
            return func(*args, **kwargs)
        return wrapper
    return decorator