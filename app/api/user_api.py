from flask import jsonify, request
from app.services.user_services import UserServices
from app.utils.response import ApiResponse
from app.extensions import api
from flask_restx import Resource

# 创建命名空间
ns = api.namespace('users', description='用户相关操作')

@ns.route('')
class UserListResource(Resource):
    @ns.doc('get_users')
    @ns.response(200, '成功')
    def get(self):
        """获取用户列表"""
        users = UserServices.get_all_users()
        return ApiResponse.success([user.to_dict() for user in users])

    @ns.doc(description="创建新用户111（接口名称）")
    @ns.response(201, '创建成功')
    @ns.response(400, '请求参数错误')
    def post(self):
        """创建新用户啊（接口方法描述）"""
        data = request.get_json()
        user = UserServices.create_user(data)
        return ApiResponse.success(user.to_dict(), status_code=201)

@ns.route('/<int:user_id>')
@ns.doc(params={'user_id': '用户ID'})
class UserResource(Resource):
    @ns.doc('get_user')
    @ns.response(200, '成功')
    @ns.response(404, '用户未找到')
    def get(self, user_id):
        """获取指定用户信息"""
        user = UserServices.get_user_by_id(user_id)
        if user:
            return ApiResponse.success(user.to_dict(),"用户已找到")
        return ApiResponse.error({"msg": "User not found"})

    @ns.doc('update_user')
    @ns.response(200, '更新成功')
    @ns.response(404, '用户未找到')
    @ns.response(400, '请求错误')
    @ns.response(401, '未登录')
    @ns.response(403, '未授权')
    def put(self, user_id):
        """更新用户信息"""
        data = request.get_json()
        user = UserServices.update_user(user_id, data)
        if user:
            return ApiResponse.success(user.to_dict())
        return ApiResponse.error({"msg": "User not found"})

    @ns.doc('delete_user')
    @ns.response(200, '删除成功')
    @ns.response(404, '用户未找到')
    def delete(self, user_id):
        """删除用户"""
        if UserServices.delete_user(user_id):
            return ApiResponse.success({"msg": "User deleted successfully"})
        return ApiResponse.error({"msg": "User not found"})
