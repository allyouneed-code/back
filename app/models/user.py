from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True,comment='主键')
    user_id = db.Column(db.String(255),unique=True,nullable=False,comment='用户标识')
    login_name = db.Column(db.String(255), nullable=False,unique=True,comment='登录名')
    user_name = db.Column(db.String(255), nullable=False,comment='用户名')
    password = db.Column(db.String(255), nullable=False,comment='加密密码')
    create_time = db.Column(db.DateTime, nullable=False, comment='创建时间')
    update_time = db.Column(db.DateTime, nullable=False,comment='更新时间')
    last_login = db.Column(db.DateTime, nullable=True,comment='最后登录时间')

    def set_password(self, password):
        """设置密码"""
        self.password = generate_password_hash(password)

    def verify_password(self, password):
        """验证密码"""
        return check_password_hash(self.password, password)

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'loginName': self.login_name,
            'userName': self.user_name,
            'createTime': self.create_time.isoformat() if self.create_time else None,
            'updateTime': self.update_time,
            'lastLogin': self.last_login.isoformat() if self.last_login else None
        }
