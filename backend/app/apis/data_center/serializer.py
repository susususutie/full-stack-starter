from flask_restx import Namespace, fields

from app.common.pagination import pagination_parser


# 第 1 步：定义 Namespace（带路径）
ns = Namespace("data_center", description="数据中心管理", path="/data_center")

# 第 2 步：定义请求/响应模型
data_center_address_model = ns.model(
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

data_center_create_req_model = ns.model(
    "CreateDataCenterRequest",
    {
        "name": fields.String(required=True, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.Nested(
            data_center_address_model, required=False, description="地址"
        ),
        "color": fields.String(required=False, description="颜色"),
    },
)

data_center_update_req_model = ns.model(
    "UpdateDataCenterRequest",
    {
        "name": fields.String(required=False, description="数据中心名称"),
        "description": fields.String(required=False, description="描述"),
        "address": fields.Nested(
            data_center_address_model, required=False, description="地址"
        ),
        "is_default": fields.Boolean(required=False, description="是否默认数据中心"),
        "color": fields.String(required=False, description="颜色"),
    },
)

data_center_res_model = ns.model(
    "DataCenterResponse",
    {
        "id": fields.Integer(description="数据中心ID"),
        "name": fields.String(description="数据中心名称"),
        "description": fields.String(description="描述"),
        "address": fields.Nested(data_center_address_model, description="地址"),
        "isDefault": fields.Boolean(description="是否默认数据中心"),
        "color": fields.String(description="颜色"),
    },
)

data_center_page_res_model = ns.model(
    "DataCenterPageResponse",
    {
        "items": fields.List(fields.Nested(data_center_res_model)),
        "total": fields.Integer(description="总数"),
        "page": fields.Integer(description="页码"),
        "perPage": fields.Integer(description="每页数量"),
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
center_page_req_args = pagination_parser.copy()
center_page_req_args.add_argument("name", type=str, required=False, location="args")

# ==================== 拓扑相关模型 ====================

topology_node_model = ns.model(
    "TopologyNode",
    {
        "id": fields.Integer(description="数据中心ID"),
        "name": fields.String(description="数据中心名称"),
        "address": fields.String(description="地址"),
        "color": fields.String(description="颜色"),
    },
)

topology_edge_model = ns.model(
    "TopologyEdge",
    {
        "id": fields.Integer(description="关系ID"),
        "source": fields.Integer(description="源数据中心ID"),
        "target": fields.Integer(description="目标数据中心ID"),
        "relationType": fields.String(description="关系类型"),
        "description": fields.String(description="关系描述"),
    },
)

topology_graph_res_model = ns.model(
    "TopologyGraphResponse",
    {
        "nodes": fields.List(fields.Nested(topology_node_model), description="节点列表"),
        "edges": fields.List(fields.Nested(topology_edge_model), description="边列表"),
    },
)

topology_relation_create_req_model = ns.model(
    "TopologyRelationCreateRequest",
    {
        "sourceCenterId": fields.Integer(
            required=True,
            description="源端数据中心ID",
        ),
        "targetCenterId": fields.Integer(
            required=True,
            description="目标端数据中心ID",
        ),
        "relationType": fields.String(
            required=False,
            default="backup",
            description="关系类型",
        ),
        "description": fields.String(required=False, description="关系描述"),
    },
)

topology_relation_update_req_model = ns.model(
    "TopologyRelationUpdateRequest",
    {
        "description": fields.String(required=False, description="关系描述"),
        "isActive": fields.Boolean(required=False, description="是否启用"),
    },
)

topology_relation_res_model = ns.model(
    "TopologyRelationResponse",
    {
        "id": fields.Integer(description="关系ID"),
        "sourceCenterId": fields.Integer(description="源端数据中心ID"),
        "targetCenterId": fields.Integer(description="目标端数据中心ID"),
        "sourceCenterName": fields.String(description="源端数据中心名称"),
        "targetCenterName": fields.String(description="目标端数据中心名称"),
        "relationType": fields.String(description="关系类型"),
        "description": fields.String(description="关系描述"),
        "isActive": fields.Boolean(description="是否启用"),
        "createdAt": fields.String(description="创建时间"),
    },
)

topology_relation_list_res_model = ns.model(
    "TopologyRelationListResponse",
    {
        "items": fields.List(fields.Nested(topology_relation_res_model)),
    },
)
