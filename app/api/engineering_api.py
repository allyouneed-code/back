from flask_restx import Resource
from flask import request
from app.extensions import api
from app.middleware.auth import login_required
from app.services.engineering_services import EngineeringServices
from app.utils.response import ApiResponse

# 定义命名空间，路径前缀为 /engineerings
engineering_ns = api.namespace('engineerings', description='工程管理')

@engineering_ns.route('')
class EngineeringListResource(Resource):
    @engineering_ns.doc('get_all_engineering')
    @engineering_ns.response(200, '成功')
    @engineering_ns.response(400,'请求错误')
    @engineering_ns.response(401,'未登录')
    @engineering_ns.response(403,'权限错误')
    @engineering_ns.response(404, '工程未找到')
    @engineering_ns.response(429, '请求过于频繁，请稍后再试')
    @engineering_ns.response(500, '服务器内部错误')
    # @login_required #登录验证注解
    def get(self):
        """获取所有未删除的工程"""
        # 调用服务层获取数据
        engineering_list = EngineeringServices.get_engineering_by_all()
        # 封装数据返回给前端页面
        if engineering_list:
            return ApiResponse.success(engineering_list, "成功返回工程列表数据")
        return ApiResponse.error("获取数据错误")

    @engineering_ns.doc(description="创建新工程（接口名称）")
    @engineering_ns.response(200, '创建成功')
    @engineering_ns.response(400, '请求参数错误')
    def post(self):
        """创建新工程"""
        data = request.get_json()
        new_engineering = EngineeringServices.create_engineering(data)
        return ApiResponse.success(new_engineering,"成功创建工程")


@engineering_ns.route('/<engineering_id>')
@engineering_ns.doc(params={'engineering_id': '工程ID'})
class Engineering_by_id(Resource):
    @engineering_ns.doc('get_engineering_by_id')
    @engineering_ns.response(200, '成功')
    @engineering_ns.response(404, '工程未找到')
    def get(self, engineering_id):
        """获取指定工程信息"""
        engineering = EngineeringServices.get_engineering_by_id(engineering_id)
        if engineering:
            return ApiResponse.success(engineering.to_dict(),"工程已找到")
        return ApiResponse.error("工程未找到", 404)

    def put(self,engineering_id):
        """"更新工程"""
        data = request.get_json()
        update_engineering = EngineeringServices.update_engineering(engineering_id,data)
        return ApiResponse.success(update_engineering, "成功修改工程")

    def delete(self,engineering_id):
        """软删除工程"""
        if EngineeringServices.delete_engineering(engineering_id):
            return ApiResponse.success({"msg": "逻辑删除工程成功"})
        return ApiResponse.error({"msg": "删除失败"})

@engineering_ns.route('/all')
class Engineering_by_project(Resource):
    @engineering_ns.doc('get_engineering_by_project')
    @engineering_ns.response(200, '成功')
    @engineering_ns.response(404, '未找到项目下对应工程')
    def get(self):
        data = EngineeringServices.fetch_project_engineerings()
        if data:
            return ApiResponse.success(data, "成功")
        return ApiResponse.error("获取数据错误")

