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
)
from app.common.response import SuccessResponse
from app.services.data_center.center_service import CenterService

# Resource 类、HTTP 方法、调用 Service 层，应该很薄，不包含业务逻辑

@ns.route("")
class DataCenters(Resource):
    @ns.expect(center_page_req_args)
    @ns.response(200, "成功", data_center_page_res_model)
    def get(self):
        args = center_page_req_args.parse_args(request)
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
