"""
自定义异常定义

用于区分业务异常和系统异常，统一错误响应格式
"""


class BaseAPIException(Exception):
    """
    基础 API 异常类

    所有自定义异常都应该继承此类
    """

    code = 100001
    message = "系统异常"
    http_code = 200

    def __init__(self, message=None):
        self.message = message or self.message
        super().__init__(self.message)


class ParamsError(BaseAPIException):
    """
    参数错误异常

    用于参数验证失败
    """

    code = 400
    message = "参数错误"

    def __init__(self, message=None):
        self.message = message or self.message
        super().__init__(self.message)


class OperationFailed(BaseAPIException):
    """
    操作失败异常

    用于业务逻辑执行失败
    """

    code = 100002
    message = "操作失败"


class DatabaseCommitError(BaseAPIException):
    """
    数据库提交失败异常

    用于数据库操作失败
    """

    code = 100003
    message = "数据库提交失败"
