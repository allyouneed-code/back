from app.extensions import db
from app.models.role_permission_connection import RolePermissionConnection
from app.models.permission import Permission
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError
import uuid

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
            
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"更新角色权限失败: {str(e)}") 