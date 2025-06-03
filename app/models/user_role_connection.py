from app.extensions import db

class UserRoleConnection(db.Model):
    __tablename__ = 'user_role_connection'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(64), nullable=False, comment='用户标识')
    role_id = db.Column(db.String(64), nullable=False, comment='角色id')

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'roleId': self.role_id
        } 