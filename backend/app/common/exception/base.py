class BaseAPIException(Exception):
    code = 100001
    message = "系统异常"
    http_code = 200

    def __init__(self, message=None):
        self.message = message or self.message
        super().__init__(self.message)


class ParamsError(BaseAPIException):
    code = 100001
    message = "参数错误"


class OperationFailed(BaseAPIException):
    code = 100002
    message = "操作失败"


class DatabaseCommitError(BaseAPIException):
    code = 100003
    message = "数据库提交失败"
