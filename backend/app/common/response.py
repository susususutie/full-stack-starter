class SuccessResponse(dict):
    def __init__(self, result=None, message="成功", code=100000):
        super().__init__(
            code=code,
            message=message,
            result=result if result is not None else {},
        )
