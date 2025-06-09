from datetime import datetime

from sqlalchemy import func

from app.extensions import db

class UserGroup(db.Model):
    __tablename__ = "user_group"

    id = db.Column(db.String(255), primary_key=True, comment="主键id、无意义")
    user_group_id = db.Column(db.String(64), unique=True, nullable=False, comment="用户组标识")
    user_group_name = db.Column(db.String(100), unique=True, nullable=False, comment="用户组名")
    user_group_description = db.Column(db.String(255), nullable=True, comment="用户组描述")
    user_group_creation_time = db.Column(db.DateTime, nullable=False, server_default=func.now(), comment="用户组创建时间")

    def to_dict(self):
        return {
            "id": self.id,
            'user_group_id': self.user_group_id,
            'user_group_name': self.user_group_name,
            'user_group_description': self.user_group_description,
            'user_group_creation_time': self.user_group_creation_time
        }