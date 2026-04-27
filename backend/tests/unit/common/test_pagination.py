import pytest
from flask import Flask
from app.common.pagination import pagination_parser


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["TESTING"] = True
    return app


class TestPaginationParser:
    def test_pagination_parser_with_valid_values(self, app):
        with app.test_request_context("/?page=2&per_page=20"):
            args = pagination_parser.parse_args()
            assert args["page"] == 2
            assert args["per_page"] == 20

    def test_pagination_parser_with_defaults(self, app):
        with app.test_request_context("/"):
            args = pagination_parser.parse_args()
            assert args["page"] == 1
            assert args["per_page"] == 10

    def test_pagination_parser_with_empty_params(self, app):
        with app.test_request_context("/?page=&per_page="):
            args = pagination_parser.parse_args()
            assert args["page"] == 1
            assert args["per_page"] == 10

    def test_pagination_parser_uses_default_when_exceeds_max(self, app):
        """超过上限时使用默认值"""
        with app.test_request_context("/?page=1&per_page=200"):
            args = pagination_parser.parse_args()
            assert args["page"] == 1
            assert args["per_page"] == 10

    def test_pagination_parser_uses_default_for_zero_page(self, app):
        """页码为 0 时使用默认值"""
        with app.test_request_context("/?page=0&per_page=10"):
            args = pagination_parser.parse_args()
            assert args["page"] == 1
            assert args["per_page"] == 10

    def test_pagination_parser_uses_default_for_negative_page(self, app):
        """页码为负数时使用默认值"""
        with app.test_request_context("/?page=-1&per_page=10"):
            args = pagination_parser.parse_args()
            assert args["page"] == 1
            assert args["per_page"] == 10
