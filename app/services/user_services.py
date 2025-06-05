from app.dao.user_dao import UserDao
from app.exceptions.custom_exceptions import BusinessError
from datetime import datetime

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
