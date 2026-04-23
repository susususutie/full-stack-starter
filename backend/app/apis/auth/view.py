from flask import request
from flask_restx import Resource

from app.apis.auth.serializer import (
    login_req_model,
    ns,
    refresh_req_model,
    register_req_model,
    token_res_model,
)
from app.common.response import SuccessResponse
from app.services.auth_service import AuthService


@ns.route("/login")
class Login(Resource):
    @ns.expect(login_req_model, validate=True)
    @ns.response(200, "成功", token_res_model)
    def post(self):
        result = AuthService.login(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/register")
class Register(Resource):
    @ns.expect(register_req_model, validate=True)
    @ns.response(200, "成功", token_res_model)
    def post(self):
        result = AuthService.register(ns.payload or {})
        return SuccessResponse(result=result)


@ns.route("/refresh")
class Refresh(Resource):
    @ns.expect(refresh_req_model, validate=True)
    @ns.response(200, "成功", token_res_model)
    def post(self):
        result = AuthService.refresh(ns.payload.get("refresh_token", ""))
        return SuccessResponse(result=result)