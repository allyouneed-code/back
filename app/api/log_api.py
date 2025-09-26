from flask import jsonify, request

from app.exceptions import DatabaseError
from app.utils.response import ApiResponse
from app.extensions import api
from flask_restx import Resource
from app.middleware.auth import login_required
from app.middleware.request_logging import log_action
from app.services.log_service import LogsServices

# 创建命名空间
log_ns = api.namespace('log', description='日志相关操作')

@log_ns.route('')
class LogListResource(Resource):
    @login_required
    @log_ns.doc('get_logs')
    @log_ns.response(200, '成功')
    def get(self):
        """获取日志列表"""
        logs = LogsServices.get_all_logs()
        return ApiResponse.success([log for log in logs])