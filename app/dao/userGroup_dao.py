from app.extensions import db
from app.models.user import User
from app.models.user_group import UserGroup
from app.models.user_group_connection import UserGroupConnection
class UserGroupDao:
    @staticmethod
    def get_user_group():
        # 获取所有用户组
        return UserGroup.query.all()


    @staticmethod
    def get_users(user_group_id):
        # 获取用户组中的用户
        users = (
            db.session.query(User)
            .join(UserGroupConnection, User.user_id == UserGroupConnection.user_id)
            .filter(UserGroupConnection.user_group_id == user_group_id)
            .all()
        )
        return users if users else None