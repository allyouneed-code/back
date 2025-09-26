from app.extensions import db

class UserGroupConnection(db.Model):
    __tablename__ = "user_group_connection"

    id = db.Column(db.String(255), primary_key=True, comment="主键id、无意义")
    user_id = db.Column(db.String(64),unique=True,nullable=False,comment='用户标识')
    user_group_id = db.Column(db.String(64), unique=True, nullable=False, comment="用户组标识")


    def to_dict(self):
        return {
            "id": self.id,
            'user_id': self.user_id,
            'user_group_id': self.user_group_id,
        }