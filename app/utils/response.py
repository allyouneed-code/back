from flask import jsonify

class ApiResponse:
    def __init__(self, code=200, message="Success", data=None, error=None):
        """
        :param code: 状态码, 默认为 200
        :param message: 提示信息, 默认为 "Success"
        :param data: 返回的数据, 默认为 None
        :param error: 错误信息, 默认为 None
        """
        self.code = code
        self.message = message
        self.data = data
        self.error = error

    def to_dict(self):
        """将 ApiResponse 转换为字典"""
        response = {
            "code": self.code,
            "message": self.message,
            "data": self.data,
            "error": self.error
        }
        # 可以根据需要去掉错误字段或自定义
        if not self.error:
            del response['error']
        return response

    def to_json(self):
        """将 ApiResponse 转换为 JSON 响应"""
        return jsonify(self.to_dict())

    @staticmethod
    def success(data=None, message="Success"):
        """返回成功响应"""
        return ApiResponse(code=200, message=message, data=data).to_json()

    @staticmethod
    def error(message="Error", code=400, error=None):
        """返回错误响应"""
        return ApiResponse(code=code, message=message, error=error).to_json()
