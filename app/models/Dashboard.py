from app.extensions import db
from sqlalchemy import SmallInteger


# 首页数据
class Project(db.Model):
    __tablename__ = 'project'
    id = db.Column(db.String(255), primary_key=True) # 主键
    project_id=db.Column(db.String(255),primary_key=False,unique=True,nullable=False,comment='项目id')# 项目id，唯一，非空
    project_name = db.Column(db.String(255), nullable=False,unique=True,comment='项目名称') # 项目名称，非空
    project_description = db.Column(db.String(255), nullable=True,comment='项目描述')# 项目描述，可空
    start_time = db.Column(db.DateTime, nullable=False, comment='开始时间')  # 开始时间，非空
    user_id = db.Column(db.String(255), nullable=False, comment='用户id')  # 用户id，非空
    end_time = db.Column(db.DateTime, nullable=False, comment='结束时间')  # 结束时间，非空
    project_status = db.Column(SmallInteger, nullable=False, comment='项目状态(0进行中，1已完成)')
    is_deleted = db.Column(SmallInteger, nullable=False, default=0,comment='0代表未删除；1代表删除')
    project_template = db.Column(SmallInteger, nullable=False, comment='项目级别(0三方，1内部，2鉴定)')

    def to_dict(self):
        return {
            'id': self.id,
            'projectId': self.project_id,
            'projectName': self.project_name,
            'projectDescription': self.project_description,
            'startTime': self.start_time.isoformat() if self.start_time else None,
            'endTime': self.end_time.isoformat() if self.end_time else None,
            'userId': self.user_id,
            'projectStatus': self.project_status,
            'projectTemplate': self.project_template,
            'isDeleted': self.is_deleted
        }
