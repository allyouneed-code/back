from typing import List
from app.dao.role_permission_dao import RolePermissionDAO
from app.utils.logger import logger
from app.exceptions.database_error import DatabaseError

class RolePermissionService:
    def __init__(self):
        self.role_permission_dao = RolePermissionDAO()

    def get_all_permissions(self):
        """获取所有权限"""
        try:
            return self.role_permission_dao.get_all_permissions()
        except Exception as e:
            logger.error(f"获取所有权限失败: {str(e)}")
            raise

    def batch_update_role_permissions(self, role_id: int, permission_ids: List[int], status: bool) -> bool:
        """批量更新角色权限状态
        
        Args:
            role_id: 角色ID
            permission_ids: 权限ID列表
            status: 权限状态（True为启用，False为禁用）
            
        Returns:
            bool: 更新是否成功
            
        Raises:
            ValueError: 当角色ID或权限ID不存在时
            DatabaseError: 当数据库操作失败时
        """
        try:
            return self.role_permission_dao.batch_update_role_permissions(role_id, permission_ids, status)
        except ValueError as e:
            logger.error(f"批量更新角色权限状态失败: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"批量更新角色权限状态失败: {str(e)}")
            raise DatabaseError(f"批量更新角色权限状态失败: {str(e)}") 