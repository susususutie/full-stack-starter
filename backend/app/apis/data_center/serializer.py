from flask_restx import Namespace, fields, reqparse

from app.common.validators import positive_int


# 第 1 步：定义 Namespace（带路径）
ns = Namespace("data_center", description="数据中心管理", path="/data_center")

# 第 2 步：定义请求/响应模型
address_model = ns.model(
    "DataCenterAddress",
    {
        "provinceCode": fields.String(required=True, description="省编码"),
        "provinceName": fields.String(required=False, description="省名称"),
        "cityCode": fields.String(required=True, description="市编码"),
        "cityName": fields.String(required=False, description="市名称"),
        "districtCode": fields.String(required=True, description="区编码"),
        "districtName": fields.String(required=False, description="区名称"),
        "detail": fields.String(required=False, description="详细地址"),
    },
)

region_option_model = ns.model(
    "RegionOption",
    {
        "code": fields.String(description="行政区编码"),
        "name": fields.String(description="行政区名称"),
        "children": fields.List(fields.Raw, description="下级行政区"),
    },
)

center_create_req_model = ns.model(
    "CreateDataCenterRequest",
    {
        "name": fields.String(required=True, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.Nested(address_model, required=False, description="地址"),
        "color": fields.String(required=False, description="颜色"),
    },
)

center_update_req_model = ns.model(
    "UpdateDataCenterRequest",
    {
        "name": fields.String(required=False, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.Nested(address_model, required=False, description="地址"),
        "is_default": fields.Boolean(required=False, description="是否默认数据中心"),
        "color": fields.String(required=False, description="颜色"),
    },
)

center_res_model = ns.model(
    "DataCenterResponse",
    {
        "id": fields.Integer(description="数据中心ID"),
        "name": fields.String(description="数据中心名称"),
        "description": fields.String(description="描述"),
        "address": fields.Nested(address_model, description="地址"),
        "is_default": fields.Boolean(description="是否默认数据中心"),
        "color": fields.String(description="颜色"),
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

region_options_res_model = ns.model(
    "RegionOptionsResponse",
    {
        "items": fields.List(fields.Nested(region_option_model)),
    },
)

delete_info_res_model = ns.model(
    "DeleteInfoResponse",
    {
        "can_delete": fields.Boolean(description="是否可删除"),
        "reason": fields.String(description="不可删除原因"),
    },
)

# 第 3 步：定义请求参数
center_page_req_args = reqparse.RequestParser()
center_page_req_args.add_argument("page", type=positive_int, default=1, location="args")
center_page_req_args.add_argument("per_page", type=positive_int, default=10, location="args")
center_page_req_args.add_argument("name", type=str, required=False, location="args")
