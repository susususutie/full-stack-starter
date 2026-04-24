"""
通用参数验证器

在 serializer 层定义参数验证逻辑
"""

from werkzeug.exceptions import BadRequest


def positive_int(value):
    """
    验证正整数（> 0）

    使用方式：
        在 RequestParser 中使用：
            center_page_req_args.add_argument("page", type=positive_int, default=1)

    抛出 BadRequest 异常，由 @api.errorhandler(HTTPException) 统一处理
    """
    if value is None or value == "":
        return value
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise BadRequest(description="必须为正整数")
    if number <= 0:
        raise BadRequest(description="必须为正整数")
    return number
