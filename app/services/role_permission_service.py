from typing import List, Dict, Any
from app.models.permission import Permission
from app.models.role_permission_connection import RolePermissionConnection
from app.models.role import Role
from app.extensions import db
from app.exceptions import DatabaseError

class RolePermissionService:
    @staticmethod
    def get_all_permissions() -> List[Dict[str, Any]]:
        """获取所有权限"""
        try:
            permissions = Permission.query.all()
            return [permission.to_dict() for permission in permissions]
        except Exception as e:
            raise DatabaseError(f"获取权限列表失败: {str(e)}")

    @staticmethod
    def get_role_permissions(role_id: str) -> List[Dict[str, Any]]:
        """获取角色的所有权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 获取角色的所有权限
            permissions = db.session.query(Permission).join(
                RolePermissionConnection,
                Permission.permission_id == RolePermissionConnection.permission_id
            ).filter(
                RolePermissionConnection.role_id == role_id
            ).all()

            return [permission.to_dict() for permission in permissions]
        except Exception as e:
            raise DatabaseError(f"获取角色权限失败: {str(e)}")

    @staticmethod
    def update_role_permissions(role_id: str, permission_ids: List[str]) -> List[Dict[str, Any]]:
        """批量更新角色的权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 检查权限是否存在
            permissions = Permission.query.filter(Permission.permission_id.in_(permission_ids)).all()
            if len(permissions) != len(permission_ids):
                raise DatabaseError("部分权限ID不存在")

            # 删除原有权限
            RolePermissionConnection.query.filter_by(role_id=role_id).delete()

            # 添加新权限
            for permission_id in permission_ids:
                connection = RolePermissionConnection(
                    role_id=role_id,
                    permission_id=permission_id
                )
                db.session.add(connection)

            db.session.commit()
            return [permission.to_dict() for permission in permissions]
        except Exception as e:
            db.session.rollback()
            raise DatabaseError(f"更新角色权限失败: {str(e)}")

    @staticmethod
    def add_permission_to_role(role_id: str, permission_id: str) -> Dict[str, Any]:
        """为角色添加权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 检查权限是否存在
            permission = Permission.query.filter_by(permission_id=permission_id).first()
            if not permission:
                raise DatabaseError(f"权限 {permission_id} 不存在")

            # 检查是否已经存在该权限
            existing = RolePermissionConnection.query.filter_by(
                role_id=role_id,
                permission_id=permission_id
            ).first()
            if existing:
                raise DatabaseError("该角色已拥有此权限")

            # 添加权限
            connection = RolePermissionConnection(
                role_id=role_id,
                permission_id=permission_id
            )
            db.session.add(connection)
            db.session.commit()

            return connection.to_dict()
        except Exception as e:
            db.session.rollback()
            raise DatabaseError(f"添加角色权限失败: {str(e)}")

    @staticmethod
    def remove_permission_from_role(role_id: str, permission_id: str) -> bool:
        """从角色移除权限"""
        try:
            # 检查角色是否存在
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"角色 {role_id} 不存在")

            # 检查权限是否存在
            permission = Permission.query.filter_by(permission_id=permission_id).first()
            if not permission:
                raise DatabaseError(f"权限 {permission_id} 不存在")

            # 删除权限
            result = RolePermissionConnection.query.filter_by(
                role_id=role_id,
                permission_id=permission_id
            ).delete()

            db.session.commit()
            return result > 0
        except Exception as e:
            db.session.rollback()
            raise DatabaseError(f"删除角色权限失败: {str(e)}") 