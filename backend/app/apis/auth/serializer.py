from flask_restx import Namespace, fields


ns = Namespace("auth", description="认证", path="/auth")

login_req_model = ns.model(
    "LoginRequest",
    {
        "username": fields.String(required=True, description="用户名"),
        "password": fields.String(required=True, description="密码"),
    },
)

user_res_model = ns.model(
    "UserResponse",
    {
        "id": fields.Integer(description="用户 ID"),
        "username": fields.String(description="用户名"),
        "email": fields.String(description="邮箱"),
        "role": fields.String(description="角色"),
        "isActive": fields.Boolean(description="是否启用"),
        "createdAt": fields.String(description="创建时间"),
    },
)

login_res_model = ns.model(
    "LoginResponse",
    {
        "access_token": fields.String(description="访问令牌"),
        "refresh_token": fields.String(description="刷新令牌"),
        "user": fields.Nested(user_res_model, description="用户信息"),
    },
)
