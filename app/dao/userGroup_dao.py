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

        # 获取用户组的成员信息
        user_group_members = (
            db.session.query(
                UserGroupConnection.user_group_id,
                User.user_id.label("user_id"),
                User.user_name
            )
            .join(User, UserGroupConnection.user_id == User.user_id)
            .all()
        )

        # 将用户组成员信息整理成字典
        members_dict = {}
        for group_id, user_id, user_name in user_group_members:
            if group_id not in members_dict:
                members_dict[group_id] = []
            members_dict[group_id].append({"userId": user_id, "userName": user_name})

        # 返回结构为列表：[{用户组信息}, ...]
        return [
            {
                "groupId": group.user_group_id,
                "groupName": group.user_group_name,
                "members": members_dict.get(group.user_group_id, []),
                "number": user_count,
                "description":group.user_group_description,
                "createTime":group.user_group_creation_time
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