from flask import Blueprint
from flask_restx import Api
from werkzeug.exceptions import HTTPException

from app.common.exception import BaseAPIException


def create_api_blueprint():
    bp = Blueprint("api", __name__)
    api = Api(
        bp,
        version="1.0",
        title="Full Stack Starter API",
        description="Mini全栈项目API文档",
        doc="/swagger",
    )
    register_error_handlers(api)
    register_namespaces(api)
    return bp


def register_error_handlers(api):
    @api.errorhandler(BaseAPIException)
    def handle_api_exception(error):
        """
        处理自定义 API 异常

        用于 Service 层抛出的业务异常（如 ParamsError、OperationFailed）
        """
        return {
            "code": error.code,
            "message": error.message,
            "result": {},
        }, error.http_code

    @api.errorhandler(HTTPException)
    def handle_http_exception(error):
        """
        处理 HTTP 异常

        Flask-RESTX 的验证器会抛出 HTTPException，
        需要统一格式化为 {code, message, result}

        核心问题（Flask-RESTX Bug）：
        Flask-RESTX 的 handle_error 方法会检查异常的 data 属性：
            data = getattr(e, 'data', default_data)
        如果异常有 data 属性，Flask-RESTX 会使用它而不是错误处理器的返回值。
        参考：https://github.com/python-restx/flask-restx/issues/33

        解决方案：
        在错误处理器中删除异常的 data 属性，强制使用处理器的返回值。
        """
        error_data = getattr(error, "data", {})

        # 从 Flask-RESTX 验证器的 errors 字段中提取错误信息
        if error_data and "errors" in error_data:
            error_fields = error_data.get("errors", {})
            messages = []
            for field, msg in error_fields.items():
                # 清除 BadRequest 前缀
                msg_str = str(msg).replace("400 Bad Request: ", "")
                messages.append(f"{field}: {msg_str}")
            message = (
                "; ".join(messages)
                if messages
                else error_data.get("message", str(error))
            )
        elif error_data and "message" in error_data:
            message = error_data["message"].replace("400 Bad Request: ", "")
        else:
            message = str(error.description or error)

        # 关键：删除 error.data，否则 Flask-RESTX 会忽略处理器的返回值
        if hasattr(error, "data"):
            delattr(error, "data")

        return {
            "code": 100001,
            "message": message,
            "result": {},
        }, 200


def register_namespaces(api):
    """
    注册所有 Namespace

    每个业务模块的 views.py 被导入时，会自动注册路由装饰器
    """
    from .auth.serializer import ns as auth_ns
    from .auth.view import ns as _auth_ns  # noqa: F401
    from .data_center.serializer import ns as data_center_ns
    from .data_center.view import ns as _data_center_ns  # noqa: F401

    api.add_namespace(auth_ns)
    api.add_namespace(data_center_ns)

    from .health import ns as health_ns

    api.add_namespace(health_ns)

    # 预留：未来添加其他模块
    # from .assets import ns as assets_ns
    # from .assets.view import ns as _assets_ns  # noqa: F401 只是为了触发路由注册
    # api.add_namespace(assets_ns)


__all__ = [
    "create_api_blueprint",
    "register_namespaces",
]
