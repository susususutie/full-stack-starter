"""
通用参数验证器

纯粹的验证函数，只负责验证，不处理业务逻辑（如默认值）
"""

from werkzeug.exceptions import BadRequest


def positive_int(value):
    """
    验证正整数（>= 1）

    这是一个纯粹的验证函数，只检查：
    1. 值是否为 None
    2. 值是否能转换为正整数（>= 1）

    Args:
        value: 输入值

    Returns:
        验证通过返回整数，失败返回 None

    Raises:
        BadRequest: 当值类型错误时（如 "abc"）

    使用方式：
        1. 基本用法：
            center_page_req_args.add_argument("page", type=positive_int, default=1)

        2. 在闭包中组合业务逻辑：
            type=lambda v: positive_int(v) or 1
    """
    if value is None:
        return None

    value_str = str(value).strip() if value else ""

    if not value_str:
        return None

    try:
        number = int(value_str)
    except (TypeError, ValueError):
        raise BadRequest(description="必须为正整数")

    if number < 1:
        return None

    return number
