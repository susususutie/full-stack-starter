from flask_restx import Namespace, fields, reqparse


ns = Namespace("user", description="用户管理", path="/user")

user_create_req_model = ns.model(
    "CreateUserRequest",
    {
        "username": fields.String(required=True, description="用户名"),
        "password": fields.String(required=True, description="密码"),
        "email": fields.String(required=True, description="邮箱"),
        "role": fields.String(required=False, description="角色", default="user"),
    },
)

user_update_req_model = ns.model(
    "UpdateUserRequest",
    {
        "email": fields.String(required=False, description="邮箱"),
        "role": fields.String(required=False, description="角色"),
        "is_active": fields.Boolean(required=False, description="是否激活"),
        "password": fields.String(required=False, description="密码"),
    },
)

user_res_model = ns.model(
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

user_page_res_model = ns.model(
    "UserPageResponse",
    {
        "items": fields.List(fields.Nested(user_res_model)),
        "total": fields.Integer(description="总数"),
        "page": fields.Integer(description="页码"),
        "per_page": fields.Integer(description="每页数量"),
    },
)

user_page_req_args = reqparse.RequestParser()
user_page_req_args.add_argument("page", type=int, default=1, location="args")
user_page_req_args.add_argument("per_page", type=int, default=10, location="args")
user_page_req_args.add_argument("username", type=str, required=False, location="args")