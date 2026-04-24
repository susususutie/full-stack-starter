from flask_restx import Namespace, Resource
from sqlalchemy import text

from app import db
from app.common.response import SuccessResponse

ns = Namespace('health', '监控信息', path='/health')


@ns.route('')
class HealthStatus(Resource):

    def get(self):
        db.session.execute(text('SELECT 1'))
        return SuccessResponse()
