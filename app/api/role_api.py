from flask import jsonify, request
from flask_restx import Resource
from app.extensions import api
from app.services.role_services import RoleService
from app.utils.response import ApiResponse
from app.middleware.auth import login_required

# 创建命名空间
role_ns = api.namespace('roles', description='角色相关操作')

@role_ns.route('')
class RoleListResource(Resource):
    @login_required
    @role_ns.doc('get_roles')
    @role_ns.response(200, '成功')
    def get(self):
        """获取角色列表"""
        roles = RoleService.get_all_roles()
        return ApiResponse.success([role.to_dict() for role in roles])

    @login_required
    @role_ns.doc(description="创建角色")
    @role_ns.response(201, '创建成功')
    @role_ns.response(400, '请求参数错误')
    def post(self):
        """创建新角色"""
        data = request.get_json()
        if not data:
            return ApiResponse.error({"msg": "请求参数错误"}, 400)
        role = RoleService.create_role(data)
        return ApiResponse.success(role.to_dict(), "创建成功")

@role_ns.route('/<string:role_id>')
@role_ns.doc(params={'role_id': '角色ID'})
class RoleResource(Resource):
    @login_required
    @role_ns.doc('get_role')
    @role_ns.response(200, '成功')
    @role_ns.response(404, '角色未找到')
    def get(self, role_id):
        """获取指定角色信息"""
        role = RoleService.get_role_by_id(role_id)
        if role:
            return ApiResponse.success(role.to_dict(), "角色已找到")
        return ApiResponse.error({"msg": "Role not found"}, 404)

    @login_required
    @role_ns.doc('update_role')
    @role_ns.response(200, '更新成功')
    @role_ns.response(404, '角色未找到')
    @role_ns.response(400, '请求错误')
    def put(self, role_id):
        """更新角色信息"""
        data = request.get_json()
        if not data:
            return ApiResponse.error({"msg": "请求参数错误"}, 400)
        role = RoleService.update_role(role_id, data)
        if role:
            return ApiResponse.success(role.to_dict(), "更新成功")
        return ApiResponse.error({"msg": "Role not found"}, 404)

    @login_required
    @role_ns.doc('delete_role')
    @role_ns.response(200, '删除成功')
    @role_ns.response(404, '角色未找到')
    @role_ns.response(400, '角色存在关联用户')
    def delete(self, role_id):
        """删除角色"""
        success, message = RoleService.delete_role(role_id)
        if success:
            return ApiResponse.success({"msg": message})
        return ApiResponse.error({"msg": message}, 400)