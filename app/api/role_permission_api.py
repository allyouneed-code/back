from flask import request
from flask_restx import Resource, fields

from app.exceptions import DatabaseError
from app.extensions import api
from app.services.role_permission_service import RolePermissionService
from app.utils.response import ApiResponse
from app.middleware.auth import login_required, register_permission, require_permission

# 创建命名空间
role_permission_ns = api.namespace('role-permissions', description='角色权限关联操作')

# 定义请求模型
permission_ids_model = role_permission_ns.model('PermissionIds', {
    'permissionIds': fields.List(fields.String, required=True, description='权限ID列表')
})

@role_permission_ns.route('')
class AllPermissionsResource(Resource):
    @login_required
    @require_permission('PERM_PERMISSION_VIEW')
    @register_permission('PERM_PERMISSION_VIEW', 3, '查看所有权限')
    @role_permission_ns.doc('get_all_permissions')
    @role_permission_ns.response(200, '成功')
    def get(self):
        """获取所有可用权限"""
        permissions = RolePermissionService.get_all_permissions()
        return ApiResponse.success(permissions)

@role_permission_ns.route('/<string:role_id>')
@role_permission_ns.doc(params={'role_id': '角色ID'})
class RolePermissionResource(Resource):
    @login_required
    @require_permission('PERM_ROLE_PERMISSION_VIEW')
    @register_permission('PERM_ROLE_PERMISSION_VIEW', 3, '查看角色权限')
    @role_permission_ns.doc('get_role_permissions')
    @role_permission_ns.response(200, '成功')
    def get(self, role_id):
        """获取角色的所有权限"""
        permissions = RolePermissionService.get_role_permissions(role_id)
        return ApiResponse.success(permissions)


@role_permission_ns.route('/<string:role_id>')
class RolePermissionResource(Resource):
    @login_required
    @require_permission('PERM_ROLE_PERMISSION_UPDATE')
    @register_permission('PERM_ROLE_PERMISSION_UPDATE', 2, '更新角色权限')
    @role_permission_ns.doc('update_role_permissions')
    @role_permission_ns.expect(permission_ids_model)
    @role_permission_ns.response(200, '更新成功')
    def put(self, role_id):
        """批量更新角色的权限"""
        data = request.get_json()
        if not data or 'permissionIds' not in data:
            return ApiResponse.error({"msg": "请求参数错误"}, 400)
        try:
            updated_permissions = RolePermissionService.update_role_permissions(role_id, data['permissionIds'])
            if updated_permissions:
                return ApiResponse.success({"permissions": updated_permissions}, "更新成功")
            return ApiResponse.error({"msg": "更新失败"}, 400)
        except DatabaseError as e:
            return ApiResponse.error({"msg": str(e)}, 500)


@role_permission_ns.route('/<string:role_id>/permissions/<string:permission_id>')
@role_permission_ns.doc(params={'role_id': '角色ID', 'permission_id': '权限ID'})
class RolePermissionConnectionResource(Resource):
    @login_required
    @require_permission('PERM_ROLE_PERMISSION_ADD')
    @register_permission('PERM_ROLE_PERMISSION_ADD', 0, '添加角色权限')
    @role_permission_ns.doc('add_permission_to_role')
    @role_permission_ns.response(200, '添加成功')
    def post(self, role_id, permission_id):
        """为角色添加权限"""
        result = RolePermissionService.add_permission_to_role(role_id, permission_id)
        return ApiResponse.success(result)

    @login_required
    @require_permission('PERM_ROLE_PERMISSION_DELETE')
    @register_permission('PERM_ROLE_PERMISSION_DELETE', 1, '删除角色权限')
    @role_permission_ns.doc('remove_permission_from_role')
    @role_permission_ns.response(200, '删除成功')
    def delete(self, role_id, permission_id):
        """从角色移除权限"""
        success = RolePermissionService.remove_permission_from_role(role_id, permission_id)
        if success:
            return ApiResponse.success({"msg": "删除成功"})
        return ApiResponse.error({"msg": "删除失败"}, 400) 