from flask import request
from flask_restx import Resource

from app.apis.data_center.serializer import (
    center_create_req_model,
    center_page_req_args,
    center_page_res_model,
    region_options_res_model,
    center_res_model,
    center_update_req_model,
    delete_info_res_model,
    ns,
)
from app.common.auth.decorators import require_auth
from app.common.response import SuccessResponse
from app.services.data_center.center_service import CenterService


@ns.route("")
class DataCenters(Resource):
    @require_auth()
    @ns.expect(center_page_req_args)
    @ns.response(200, "成功", center_page_res_model)
    def get(self):
        args = center_page_req_args.parse_args(request)
        result = CenterService.get_center_page(args)
        return SuccessResponse(result=result)

    @require_auth()
    @ns.expect(center_create_req_model, validate=True)
    @ns.response(200, "成功", center_res_model)
    def post(self):
        result = CenterService.create_center(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/regions")
class DataCenterRegions(Resource):
    @require_auth()
    @ns.response(200, "成功", region_options_res_model)
    def get(self):
        result = {"items": CenterService.get_region_options()}
        return SuccessResponse(result=result)


@ns.route("/<int:center_id>")
class DataCenterDetail(Resource):
    @require_auth()
    @ns.response(200, "成功", center_res_model)
    def get(self, center_id):
        result = CenterService.get_center_detail(center_id)
        return SuccessResponse(result=result)

    @require_auth()
    @ns.expect(center_update_req_model, validate=True)
    @ns.response(200, "成功", center_res_model)
    def put(self, center_id):
        result = CenterService.update_center(center_id, ns.payload or {})
        return SuccessResponse(result=result)

    @require_auth()
    def delete(self, center_id):
        result = CenterService.delete_center(center_id)
        return SuccessResponse(result=result)


@ns.route("/<int:center_id>/delete_info")
class DataCenterDeleteInfo(Resource):
    @require_auth()
    @ns.response(200, "成功", delete_info_res_model)
    def get(self, center_id):
        result = CenterService.get_delete_info(center_id)
        return SuccessResponse(result=result)
