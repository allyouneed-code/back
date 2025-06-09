from app.dao.role_dao import RoleDAO
from app.exceptions import DatabaseError

class RoleService:
    @staticmethod
    def get_all_roles():
        """获取所有角色"""
        return RoleDAO.get_all_roles()

    @staticmethod
    def get_role_by_id(role_id):
        """根据ID获取角色"""
        return RoleDAO.get_role_by_id(role_id)

    @staticmethod
    def create_role(role_data):
        """创建新角色"""
        return RoleDAO.create_role(role_data)

    @staticmethod
    def update_role(role_id, role_data):
        """更新角色信息"""
        return RoleDAO.update_role(role_id, role_data)

    @staticmethod
    def delete_role(role_id):
        """删除角色"""
        return RoleDAO.delete_role(role_id)