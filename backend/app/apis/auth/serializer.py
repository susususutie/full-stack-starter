from flask_restx import Namespace, fields


ns = Namespace("auth", description="认证管理", path="/auth")

login_req_model = ns.model(
    "LoginRequest",
    {
        "username": fields.String(required=True, description="用户名"),
        "password": fields.String(required=True, description="密码"),
    },
)

register_req_model = ns.model(
    "RegisterRequest",
    {
        "username": fields.String(required=True, description="用户名"),
        "password": fields.String(required=True, description="密码"),
        "email": fields.String(required=True, description="邮箱"),
        "role": fields.String(required=False, description="角色", default="user"),
    },
)

refresh_req_model = ns.model(
    "RefreshRequest",
    {
        "refresh_token": fields.String(required=True, description="Refresh Token"),
    },
)

user_model = ns.model(
    "UserResponse",
    {
        "id": fields.Integer(description="用户ID"),
        "username": fields.String(description="用户名"),
        "email": fields.String(description="邮箱"),
        "role": fields.String(description="角色"),
        "is_active": fields.Boolean(description="是否激活"),
        "created_at": fields.String(description="创建时间"),
    },
)

token_res_model = ns.model(
    "TokenResponse",
    {
        "access_token": fields.String(description="访问令牌"),
        "refresh_token": fields.String(description="刷新令牌"),
        "expires_in": fields.Integer(description="过期时间(秒)"),
        "token_type": fields.String(description="令牌类型"),
        "user": fields.Nested(user_model, description="用户信息"),
    },
)