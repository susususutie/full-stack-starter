from flask import request
from flask_restx import Resource

from .serializer import (
    center_page_req_args,
    data_center_create_req_model,
    data_center_page_res_model,
    data_center_res_model,
    data_center_update_req_model,
    delete_info_res_model,
    region_options_res_model,
    ns,
    topology_graph_res_model,
    topology_relation_create_req_model,
    topology_relation_list_res_model,
    topology_relation_res_model,
    topology_relation_update_req_model,
)
from app.common.exception import ParamError
from app.common.response import SuccessResponse
from app.services.data_center.center_service import CenterService
from app.services.data_center.topology_service import TopologyService

# Resource 类、HTTP 方法、调用 Service 层，应该很薄，不包含业务逻辑

@ns.route("")
class DataCenters(Resource):
    @ns.expect(center_page_req_args)
    @ns.response(200, "成功", data_center_page_res_model)
    def get(self):
        args = center_page_req_args.parse_args(request)
        per_page = args.pop("per_page")
        args["perPage"] = args.get("perPage") or per_page
        result = CenterService.get_center_page(args)
        return SuccessResponse(result=result)

    @ns.expect(data_center_create_req_model, validate=True)
    @ns.response(200, "成功", data_center_res_model)
    def post(self):
        result = CenterService.create_center(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/regions")
class DataCenterRegions(Resource):
    @ns.response(200, "成功", region_options_res_model)
    def get(self):
        result = {"items": CenterService.get_region_options()}
        return SuccessResponse(result=result)


@ns.route("/<int:center_id>")
class DataCenterDetail(Resource):
    @ns.response(200, "成功", data_center_res_model)
    def get(self, center_id):
        result = CenterService.get_center_detail(center_id)
        return SuccessResponse(result=result)

    @ns.expect(data_center_update_req_model, validate=True)
    @ns.response(200, "成功", data_center_res_model)
    def put(self, center_id):
        result = CenterService.update_center(center_id, ns.payload or {})
        return SuccessResponse(result=result)

    def delete(self, center_id):
        result = CenterService.delete_center(center_id)
        return SuccessResponse(result=result)


@ns.route("/<int:center_id>/delete_info")
class DataCenterDeleteInfo(Resource):
    @ns.response(200, "成功", delete_info_res_model)
    def get(self, center_id):
        result = CenterService.get_delete_info(center_id)
        return SuccessResponse(result=result)


# ==================== 拓扑相关接口 ====================


@ns.route("/topology")
class DataCenterTopology(Resource):
    @ns.response(200, "成功", topology_graph_res_model)
    def get(self):
        """获取拓扑图数据"""
        result = TopologyService.get_topology_graph()
        return SuccessResponse(result=result)


@ns.route("/topology/relations")
class TopologyRelations(Resource):
    @ns.response(200, "成功", topology_relation_list_res_model)
    def get(self):
        """获取拓扑关系列表"""
        result = {"items": TopologyService.get_relation_list()}
        return SuccessResponse(result=result)

    @ns.expect(topology_relation_create_req_model, validate=True)
    @ns.response(200, "成功", topology_relation_res_model)
    def post(self):
        """创建拓扑关系"""
        result = TopologyService.create_relation(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/topology/relations/<int:relation_id>")
class TopologyRelationDetail(Resource):
    @ns.response(200, "成功", topology_relation_res_model)
    def get(self, relation_id):
        """获取拓扑关系详情"""
        items = TopologyService.get_relation_list()
        item = next((i for i in items if i["id"] == relation_id), None)
        if not item:
            raise ParamError(message="拓扑关系不存在")
        return SuccessResponse(result=item)

    @ns.expect(topology_relation_update_req_model, validate=True)
    @ns.response(200, "成功", topology_relation_res_model)
    def put(self, relation_id):
        """更新拓扑关系"""
        result = TopologyService.update_relation(relation_id, ns.payload or {})
        return SuccessResponse(result=result)

    def delete(self, relation_id):
        """删除拓扑关系"""
        TopologyService.delete_relation(relation_id)
        return SuccessResponse(message="删除成功")
