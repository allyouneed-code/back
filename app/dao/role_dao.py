import uuid

from app.extensions import db
from app.models.role import Role
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError

from app.models.role_permission_connection import RolePermissionConnection


class RoleDAO:
    @staticmethod
    def get_all_roles():
        """获取所有角色"""
        try:
            role_list=Role.query.all()
            roles_data=[role.to_dict() for role in role_list]
            return roles_data
        except SQLAlchemyError as e:
            raise DatabaseError("Failed to retrieve roles") from e

    @staticmethod
    def get_role_by_id(role_id):
        """根据ID获取角色"""
        try:
            return Role.query.filter(Role.role_id==role_id)
        except SQLAlchemyError as e:
            raise DatabaseError(f"Failed to retrieve role with ID {role_id}") from e

    @staticmethod
    def create_role_dao(role_data):
        """创建新角色"""
        try:
            new_role = Role(
                id=role_data['id'],
                role_id=role_data['roleId'],
                role_name=role_data['roleName'],
                role_description=role_data['roleDescription'],
                role_scope=role_data['roleScope'],
                create_time=role_data['createTime']
            )
            db.session.add(new_role)

            # 添加新的权限
            new_connections = []
            # 删除现有的所有权限
            RolePermissionConnection.query.filter_by(role_id=new_role.role_id).delete()

            # 添加新的权限
            for permission_id in role_data['permissionIds']:
                new_connection = RolePermissionConnection(
                    id=str(uuid.uuid4()),
                    role_id=new_role.role_id,
                    permission_id=permission_id
                )
                db.session.add(new_connection)
                new_connections.append(new_connection)

            db.session.commit()
            return new_role
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError("Failed to create role") from e

    @staticmethod
    def update_role(role_id, role_data):
        """更新角色信息"""
        try:
            role = Role.query.filter(Role.role_id == role_id).first()
            if not role:
                return None  # 角色不存在
            # 检查角色名称是否重复
            existing_role = Role.query.filter(
                Role.role_name == role_data.get('roleName'),
                Role.role_id != role_id
            ).first()
            if existing_role:
                raise ValueError("角色名称已存在")

            update_project = {
                'role_name': role_data.get('roleName'),
                'role_description': role_data.get('roleDescription'),
                'role_scope': role_data.get('roleScope'),
                'create_time': role_data.get('createTime')
            }
            # 更新角色信息
            for key, value in update_project.items():
                if value is not None:  # 只更新非空值
                    setattr(role, key, value)

            # 添加新的权限
            new_connections = []
            # 删除现有的所有权限
            RolePermissionConnection.query.filter_by(role_id=role_id).delete()

            # 添加新的权限
            for permission_id in role_data['rolePermissions']:
                new_connection = RolePermissionConnection(
                    id=str(uuid.uuid4()),
                    role_id=role_id,
                    permission_id=permission_id
                )
                db.session.add(new_connection)
                new_connections.append(new_connection)

            db.session.commit()
            return role  # 返回更新后的 Role 对象
        except ValueError as e:
            db.session.rollback()
            raise ValueError(str(e))
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"Failed to update role with ID {role_id}") from e

    @staticmethod
    def delete_role(role_id):
        """删除角色及其相关权限连接"""
        try:
            # 查询角色
            role = Role.query.filter_by(role_id=role_id).first()
            if not role:
                raise DatabaseError(f"Role with ID {role_id} does not exist")

            # 删除角色相关的权限连接
            RolePermissionConnection.query.filter_by(role_id=role_id).delete(synchronize_session=False)
            # 删除角色
            db.session.delete(role)
            # 提交事务
            db.session.commit()
            return role
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"Failed to delete role with ID {role_id}") from e

    @staticmethod
    def get_role_by_name(role_name):
        """根据角色名称获取项目"""
        try:
            return Role.query.filter_by(role_name=role_name).first()
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取项目失败: {str(e)}")