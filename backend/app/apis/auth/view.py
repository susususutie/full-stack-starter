from datetime import UTC, datetime, timedelta

import jwt
from flask import current_app
from flask_restx import Resource

from .serializer import login_req_model, login_res_model, ns
from app.common.exception import ParamError
from app.common.response import SuccessResponse
from app.models.user import User


def _create_token(user: User, token_type: str, expires_seconds: int) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "type": token_type,
        "iat": now,
        "exp": now + timedelta(seconds=expires_seconds),
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


@ns.route("/login")
class AuthLogin(Resource):
    @ns.expect(login_req_model, validate=True)
    @ns.response(200, "成功", login_res_model)
    def post(self):
        payload = ns.payload or {}
        username = payload.get("username")
        password = payload.get("password")
        user = User.query.filter_by(username=username).first()
        if not user or not user.is_active or not user.check_password(password):
            raise ParamError(message="用户名或密码错误")

        return SuccessResponse(
            result={
                "access_token": _create_token(
                    user,
                    "access",
                    current_app.config["JWT_ACCESS_TOKEN_EXPIRES"],
                ),
                "refresh_token": _create_token(
                    user,
                    "refresh",
                    current_app.config["JWT_REFRESH_TOKEN_EXPIRES"],
                ),
                "user": user.serialize(),
            },
            message="登录成功",
        )
