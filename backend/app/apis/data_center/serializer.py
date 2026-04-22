from flask_restx import Namespace, fields, reqparse


ns = Namespace("data_center", description="数据中心管理", path="/data_center")

center_create_req_model = ns.model(
    "CreateDataCenterRequest",
    {
        "name": fields.String(required=True, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.String(required=False, description="地址"),
    },
)

center_update_req_model = ns.model(
    "UpdateDataCenterRequest",
    {
        "name": fields.String(required=False, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.String(required=False, description="地址"),
        "is_default": fields.Boolean(required=False, description="是否默认数据中心"),
    },
)

center_res_model = ns.model(
    "DataCenterResponse",
    {
        "id": fields.Integer(description="数据中心ID"),
        "name": fields.String(description="数据中心名称"),
        "description": fields.String(description="描述"),
        "address": fields.String(description="地址"),
        "is_default": fields.Boolean(description="是否默认数据中心"),
    },
)

center_page_res_model = ns.model(
    "DataCenterPageResponse",
    {
        "items": fields.List(fields.Nested(center_res_model)),
        "total": fields.Integer(description="总数"),
        "page": fields.Integer(description="页码"),
        "per_page": fields.Integer(description="每页数量"),
    },
)

delete_info_res_model = ns.model(
    "DeleteInfoResponse",
    {
        "can_delete": fields.Boolean(description="是否可删除"),
        "reason": fields.String(description="不可删除原因"),
    },
)

center_page_req_args = reqparse.RequestParser()
center_page_req_args.add_argument("page", type=int, default=1, location="args")
center_page_req_args.add_argument("per_page", type=int, default=10, location="args")
center_page_req_args.add_argument("name", type=str, required=False, location="args")
