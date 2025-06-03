from app.extensions import db

class RolePermissionConnection(db.Model):
    __tablename__ = 'role_permission_connection'
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.String(64), nullable=False, comment='角色id')
    permission_id = db.Column(db.String(64), nullable=False, comment='权限标识')

    def to_dict(self):
        return {
            'id': self.id,
            'roleId': self.role_id,
            'permissionId': self.permission_id
        } 