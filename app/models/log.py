from datetime import datetime

from app.extensions import db

class Log(db.Model):
    __tablename__ = 'log'

    id = db.Column(db.String(255), primary_key=True,nullable=False, comment='主键，无实际意义')
    log_id = db.Column(db.String(255), unique=True,nullable=False, comment='日志标识')
    user_id = db.Column(db.String(255), nullable=False, comment='用户id')
    operation_content = db.Column(db.String(255), nullable=False, comment='操作内容')
    operation_model = db.Column(db.String(255), nullable=False, comment='操作模块')
    ip_address = db.Column(db.String(255), nullable=False,comment='IP地址')
    operation_time = db.Column(db.DateTime, nullable=False, default=datetime.now(), comment='操作时间')
    result_status = db.Column(db.Integer, nullable=False, comment='响应结果')

    def to_dict(self):
        return {
            'id': self.id,
            'logId': self.log_id,
            'userId': self.user_id,
            'operationContent': self.operation_content,
            'operationModel': self.operation_model,
            'ipAddress': self.ip_address,
            'operationTime': self.operation_time,
            'resultStatus': self.result_status,
        }