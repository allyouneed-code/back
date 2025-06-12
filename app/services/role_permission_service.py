from app.dao.role_permission_dao import RolePermissionDAO
from app.exceptions import DatabaseError

class RolePermissionService:
    @staticmethod
    def get_role_permissions(role_id):
        """获取角色的所有权限1"""
        return RolePermissionDAO.get_role_permissions(role_id)

    @staticmethod
    def add_permission_to_role(role_id, permission_id):
        """为角色添加权限"""
        return RolePermissionDAO.add_permission_to_role(role_id, permission_id)

    @staticmethod
    def remove_permission_from_role(role_id, permission_id):
        """从角色移除权限"""
        return RolePermissionDAO.remove_permission_from_role(role_id, permission_id)

    @staticmethod
    def update_role_permissions(role_id, permission_ids):
        """批量更新角色的权限"""
        return RolePermissionDAO.update_role_permissions(role_id, permission_ids)

    @staticmethod
    def get_all_permissions():
        """获取所有可用权限"""
        return RolePermissionDAO.get_all_permissions() 