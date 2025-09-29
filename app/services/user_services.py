from app.dao.user_dao import UserDao
from app.exceptions.custom_exceptions import BusinessError
from datetime import datetime
from app.models.user_role_connection import UserRoleConnection
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission_connection import RolePermissionConnection
from app.extensions import db

class UserServices:
    @staticmethod
    def get_all_users():
        """获取所有用户"""
        return UserDao.get_all_users()

    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        user = UserDao.get_user_by_id(user_id)
        if not user:
            raise BusinessError("用户不存在")
        return user

    @staticmethod
    def authenticate(loginName, password):
        return UserDao.authenticate(loginName,password)

    @staticmethod
    def get_user_roles_and_permissions(user_id):
        """获取指定用户的角色列表与权限列表"""
        # 查询用户的角色ID集合
        user_roles = UserRoleConnection.query.filter_by(user_id=user_id).all()
        role_ids = [ur.role_id for ur in user_roles]

        # 角色详细信息
        roles = []
        if role_ids:
            roles = Role.query.filter(Role.role_id.in_(role_ids)).all()

        # 权限集合（去重）
        permissions = []
        if role_ids:
            permissions = db.session.query(Permission).join(
                RolePermissionConnection,
                Permission.permission_id == RolePermissionConnection.permission_id
            ).filter(
                RolePermissionConnection.role_id.in_(role_ids)
            ).distinct().all()

        return {
            'roles': [r.to_dict() for r in roles],
            'permissions': [p.to_dict() for p in permissions]
        }

    @staticmethod
    def update_user(user_id, user_data):
        """更新用户信息"""
        # 检查用户是否存在
        user = UserDao.get_user_by_id(user_id)
        if not user:
            raise BusinessError("用户不存在")

        # 如果要更新登录名，检查是否与其他用户重复
        if 'loginName' in user_data and user_data['loginName'] != user.login_name:
            if UserDao.get_user_by_login_name(user_data['loginName']):
                raise BusinessError("登录名已存在")

        return UserDao.update_user(user_id, user_data)

    @staticmethod
    def delete_user(user_id):
        """删除用户"""
        if not UserDao.delete_user(user_id):
            raise BusinessError("用户不存在")
        return True

    @staticmethod
    def create_user(user):
        """新增用户"""
        return UserDao.create_user(user)
