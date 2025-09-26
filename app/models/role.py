from app.extensions import db
from sqlalchemy import SmallInteger


class Role(db.Model):
    __tablename__ = 'role'
    id = db.Column(db.String(255), primary_key=True) # 主键
    role_id=db.Column(db.String(255),primary_key=False,unique=True,nullable=False,comment='角色id')
    role_name = db.Column(db.String(255), nullable=False,unique=True,comment='角色名称')
    role_description = db.Column(db.String(255), nullable=True,comment='角色描述')
    role_scope = db.Column(SmallInteger, nullable=False, comment='作用域(0系统角色，1团队角色)')
    create_time = db.Column(db.DateTime, nullable=False, comment='创建时间')

    def to_dict(self):
        return {
            'id': self.id,
            'roleId': self.role_id,
            'roleName': self.role_name,
            'roleDescription': self.role_description,
            'createTime': self.create_time.isoformat() if self.create_time else None,
            'roleScope': self.role_scope,
        }
