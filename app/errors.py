from flask import jsonify
from werkzeug.exceptions import HTTPException
from .exceptions import BaseError

def register_error_handlers(app):
    """注册全局错误处理器"""
    
    @app.errorhandler(BaseError)
    def handle_base_error(error):
        """处理所有自定义异常"""
        return jsonify(error.to_dict()), error.code

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad Request',
            'message': str(error)
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'Unauthorized',
            'message': '请先登录'
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'Forbidden',
            'message': '没有权限执行此操作'
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not Found',
            'message': '请求的资源不存在'
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'error': 'Method Not Allowed',
            'message': '不支持的请求方法'
        }), 405

    @app.errorhandler(429)
    def too_many_requests(error):
        return jsonify({
            'error': 'Too Many Requests',
            'message': '请求过于频繁，请稍后再试'
        }), 429

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            'error': 'Internal Server Error',
            'message': '服务器内部错误'
        }), 500

    @app.errorhandler(Exception)
    def handle_exception(error):
        """处理所有未捕获的异常"""
        # 如果是HTTP异常，使用其状态码
        if isinstance(error, HTTPException):
            response = {
                'error': error.name,
                'message': error.description
            }
            return jsonify(response), error.code

        # 其他异常返回500
        app.logger.error(f'Unhandled exception: {str(error)}')
        return jsonify({
            'error': 'Internal Server Error',
            'message': '服务器内部错误'
        }), 500 