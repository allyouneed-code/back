from sqlalchemy import func

from app.extensions import db
from app.models.user import User
from app.models.user_group import UserGroup
from app.models.user_group_connection import UserGroupConnection
class UserGroupDao:
    @staticmethod
    def get_user_group():
        # 获取所有用户组及每组包含的用户数量
        result = (
            db.session.query(
                UserGroup,
                func.count(UserGroupConnection.user_id).label("user_count")
            )
            .outerjoin(UserGroupConnection, UserGroup.user_group_id == UserGroupConnection.user_group_id)
            .group_by(UserGroup.user_group_id)
            .all()
        )

        # 返回结构为列表：[{用户组信息}, ...]
        return [
            {
                **group.to_dict(),
                "user_count": user_count
            }
            for group, user_count in result
        ]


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