from app.extensions import db
from app.models.role import Role
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError

from app.utils.tools import Tools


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
            db.session.commit()
            return new_role
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError("Failed to create role") from e

    @staticmethod
    def update_role(role_id, role_data):
        """更新角色信息"""
        try:
            role = Role.query.filter(Role.role_id==role_id)
            if role:
                role.role_name = role_data.get('role_name', role.role_name)
                role.role_description = role_data.get('role_description', role.role_description)
                role.role_scope = role_data.get('role_scope', role.role_scope)
                db.session.commit()
            return role
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"Failed to update role with ID {role_id}") from e

    @staticmethod
    def delete_role(role_id):
        """删除角色"""
        try:
            role = Role.query.filter(Role.role_id==role_id)
            if role:
                db.session.delete(role)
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