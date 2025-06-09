from app.dao.userGroup_dao import UserGroupDao

class UserGroupServices:
    @staticmethod
    def get_user_group():
        # 获取所有用户组
        group = UserGroupDao.get_user_group()
        return [g.to_dict() for g in group] if group else []

    @staticmethod
    def get_users(user_group_id):
        # 获取用户组下的所有用户
        users = UserGroupDao.get_users(user_group_id)
        return [user.to_dict() for user in users] if users else []