from flask_restx import Resource
from flask import request
from app.extensions import api
from app.services.engineering_services import EngineeringServices
from app.utils.response import ApiResponse

# 定义命名空间，路径前缀为 /engineerings
ns = api.namespace('engineerings', description='工程管理')

@ns.route('')
class EngineeringListResource(Resource):
    @ns.doc('get_all_engineering')
    @ns.response(200, '成功')
    @ns.response(400,'请求错误')
    @ns.response(401,'未登录')
    @ns.response(403,'权限错误')
    @ns.response(404, '工程未找到')
    @ns.response(429, '请求过于频繁，请稍后再试')
    @ns.response(500, '服务器内部错误')
    def get(self):
        """获取所有未删除的工程"""
        # 调用服务层获取数据
        engineering_list = EngineeringServices.get_engineering_by_all()
        # 封装数据返回给前端页面
        if engineering_list:
            return ApiResponse.success(engineering_list, "成功返回工程列表数据")
        return ApiResponse.error("获取数据错误")

    def post(self):
        """创建新工程"""
        data = request.get_json()
        new_engineering = EngineeringServices.create_engineering(data)
        return ApiResponse.success(new_engineering,"成功创建工程")


    # @ns.doc('create_engineering')
    # @ns.response(201, '创建成功')
    # @ns.response(400, '请求参数错误')
    # def post(self):
    #     """创建工程"""
    #
    #
    #
    # @ns.doc('create_user')
    # @ns.response(201, '创建成功')
    # @ns.response(400, '请求参数错误')
    # def post(self):
    #     """创建新用户"""
    #     data = request.get_json()
    #     user = UserServices.create_user(data)
    #     return ApiResponse.success(user.to_dict(), status_code=201)