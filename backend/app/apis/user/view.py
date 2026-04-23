from flask import request
from flask_restx import Resource

from app.apis.user.serializer import (
    ns,
    user_create_req_model,
    user_page_req_args,
    user_page_res_model,
    user_res_model,
    user_update_req_model,
)
from app.common.auth.decorators import require_auth, require_role
from app.common.response import SuccessResponse
from app.services.user_service import UserService


@ns.route("")
class Users(Resource):
    @require_auth()
    @require_role("admin")
    @ns.expect(user_page_req_args)
    @ns.response(200, "成功", user_page_res_model)
    def get(self):
        args = user_page_req_args.parse_args(request)
        result = UserService.get_user_page(args)
        return SuccessResponse(result=result)

    @require_auth()
    @require_role("admin")
    @ns.expect(user_create_req_model, validate=True)
    @ns.response(200, "成功", user_res_model)
    def post(self):
        result = UserService.create_user(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/<int:user_id>")
class UserDetail(Resource):
    @require_auth()
    @require_role("admin")
    @ns.response(200, "成功", user_res_model)
    def get(self, user_id):
        result = UserService.get_user_detail(user_id)
        return SuccessResponse(result=result)

    @require_auth()
    @require_role("admin")
    @ns.expect(user_update_req_model, validate=True)
    @ns.response(200, "成功", user_res_model)
    def put(self, user_id):
        result = UserService.update_user(user_id, ns.payload or {})
        return SuccessResponse(result=result)

    @require_auth()
    @require_role("admin")
    @ns.response(200, "成功")
    def delete(self, user_id):
        result = UserService.delete_user(user_id)
        return SuccessResponse(result=result)