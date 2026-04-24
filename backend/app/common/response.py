class SuccessResponse(dict):
    def __init__(self, result=None, message="成功", code=100000):
        super().__init__(
            code=code,
            message=message,
            result=result if result is not None else {},
        )


class ErrorResponse(dict):
    def __init__(self, message="错误", code=100001):
        super().__init__(
            code=code,
            message=message,
            result={},
        )
