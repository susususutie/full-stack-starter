from flask_restx import reqparse

from .validator import positive_int


def _validate_page(value):
    """
    验证页码：正整数，默认为 1
    """
    result = positive_int(value)
    return result if result is not None else 1


def _validate_per_page(value):
    """
    验证每页数量：正整数，最大 100，默认为 10
    """
    result = positive_int(value)
    if result is None:
        return 10
    if result > 100:
        return 10
    return result


pagination_parser = reqparse.RequestParser()
pagination_parser.add_argument(
    "page",
    type=_validate_page,
    default=1,
    location="args"
)
pagination_parser.add_argument(
    "per_page",
    type=_validate_per_page,
    default=10,
    location="args"
)
pagination_parser.add_argument(
    "perPage",
    type=_validate_per_page,
    required=False,
    location="args"
)
