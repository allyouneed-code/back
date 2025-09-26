from app.extensions import db
from sqlalchemy import SmallInteger

class Permission(db.Model):
    __tablename__ = 'permission'
    id = db.Column(db.Integer, primary_key=True)
    permission_id = db.Column(db.String(64), unique=True, nullable=False, comment='权限标识')
    permission_name = db.Column(db.String(100), nullable=False, comment='权限名称')
    description = db.Column(db.String(255), nullable=True, comment='权限描述')
    opt_type = db.Column(SmallInteger, nullable=False, comment='操作类型(0:增,1:删，2:改，3：查)')
    inter_route = db.Column(db.String(255), nullable=False, comment='接口路径')
    resource_route = db.Column(db.String(255), nullable=False, comment='资源类型（菜单路径）')

    def to_dict(self):
        return {
            'id': self.id,
            'permissionId': self.permission_id,
            'permissionName': self.permission_name,
            'description': self.description,
            'optType': self.opt_type,
            'interRoute': self.inter_route,
            'resourceRoute': self.resource_route
        } 