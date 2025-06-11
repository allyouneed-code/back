from app.extensions import db
from app.models.role_permission_connection import RolePermissionConnection
from app.models.permission import Permission
from app.models.role import Role
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError
import uuid
from typing import List
import logging

logger = logging.getLogger(__name__)

class RolePermissionDAO:
    @staticmethod
    def get_all_permissions():
        """获取所有可用权限"""
        try:
            permissions = Permission.query.all()
            return [permission.to_dict() for permission in permissions]
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取权限列表失败: {str(e)}")

    @staticmethod
    def get_role_permissions(role_id):
        """获取角色的所有权限"""
        try:
            permissions = RolePermissionConnection.query.filter_by(role_id=role_id).all()
            return [permission.to_dict() for permission in permissions]
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取角色权限失败: {str(e)}")

    @staticmethod
    def add_permission_to_role(role_id, permission_id):
        """为角色添加权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 检查是否已存在该权限
            existing = RolePermissionConnection.query.filter_by(
                role_id=role_id,
                permission_id=permission_id
            ).first()
            
            if existing:
                return existing.to_dict()
            
            new_connection = RolePermissionConnection(
                id=str(uuid.uuid4()),
                role_id=role_id,
                permission_id=permission_id
            )
            db.session.add(new_connection)
            db.session.commit()
            return new_connection.to_dict()
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"添加角色权限失败: {str(e)}")

    @staticmethod
    def remove_permission_from_role(role_id, permission_id):
        """从角色移除权限"""
        try:
            connection = RolePermissionConnection.query.filter_by(
                role_id=role_id,
                permission_id=permission_id
            ).first()
            
            if connection:
                db.session.delete(connection)
                db.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"移除角色权限失败: {str(e)}")

    @staticmethod
    def update_role_permissions(role_id, permission_ids):
        """批量更新角色的权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 添加新的权限
            new_connections = []
            # 删除现有的所有权限
            RolePermissionConnection.query.filter_by(role_id=role_id).delete()
            
            # 添加新的权限
            for permission_id in permission_ids:
                new_connection = RolePermissionConnection(
                    id=str(uuid.uuid4()),
                    role_id=role_id,
                    permission_id=permission_id
                )
                db.session.add(new_connection)
                new_connections.append(new_connection)
            
            db.session.commit()
            # 返回更新后的权限列表
            updated_permissions = [conn.permission_id for conn in new_connections]
            return updated_permissions
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"更新角色权限失败: {str(e)}")

    def batch_update_role_permissions(self, role_id: int, permission_ids: List[int], status: bool) -> bool:
        """批量更新角色权限状态
        
        Args:
            role_id: 角色ID
            permission_ids: 权限ID列表
            status: 权限状态（True为启用，False为禁用）
            
        Returns:
            bool: 更新是否成功
        """
        try:
            with self.db.get_connection() as conn:
                with conn.cursor() as cursor:
                    # 首先检查角色是否存在
                    cursor.execute("SELECT id FROM roles WHERE id = %s", (role_id,))
                    if not cursor.fetchone():
                        raise ValueError(f"角色ID {role_id} 不存在")
                    
                    # 检查所有权限是否存在
                    placeholders = ','.join(['%s'] * len(permission_ids))
                    cursor.execute(f"SELECT id FROM permissions WHERE id IN ({placeholders})", permission_ids)
                    found_permissions = cursor.fetchall()
                    if len(found_permissions) != len(permission_ids):
                        raise ValueError("部分权限ID不存在")
                    
                    # 批量更新或插入权限状态
                    for permission_id in permission_ids:
                        cursor.execute("""
                            INSERT INTO role_permissions (role_id, permission_id, status)
                            VALUES (%s, %s, %s)
                            ON DUPLICATE KEY UPDATE status = %s
                        """, (role_id, permission_id, status, status))
                    
                    conn.commit()
                    return True
        except Exception as e:
            logger.error(f"批量更新角色权限状态失败: {str(e)}")
            raise 