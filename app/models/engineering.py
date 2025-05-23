from sqlalchemy import func

from app.extensions import db

class Engineering(db.Model):
    __tablename__ = 'engineering'

    id = db.Column(db.String(255), primary_key=True, nullable=False, comment='主键，无实际意义')
    engineering_id = db.Column(db.String(255), unique=True, nullable=False, comment='工程标识')
    project_id = db.Column(db.String(255), index=True, nullable=False, comment='所属项目的标识')
    user_id = db.Column(db.String(255), index=True, nullable=False, comment='负责人，通过用户标识去查询用户名')
    engineering_name = db.Column(db.String(255), nullable=False, comment='工程名称')
    test_level = db.Column(db.SmallInteger, nullable=False, comment='测试级别,0-系统测试，1-配置项测试，2-单元测试')
    user_group_id = db.Column(db.String(255), index=True, nullable=False, comment='所属团队的标识')
    create_time = db.Column(db.DateTime, nullable=False, server_default=func.now(), comment='记录工程创建的时间')
    engineering_description = db.Column(db.String(255), nullable=True, comment='工程描述，可以为空')
    is_deleted = db.Column(db.SmallInteger, nullable=False, default=0, comment='是否删除，0-未删除，1-已删除')
    engineering_status = db.Column(db.SmallInteger, nullable=False, default=0, comment='工程状态，0-进行中，1-已完成')
    engineering_template = db.Column(db.String(255), nullable=False, comment='工程模板')

    def to_dict(self):
        return {
            "id": str(self.id),
            'engineering_id': self.engineering_id,
            'project_id': self.project_id,
            'userId': self.user_id,
            'engineeringName': self.engineering_name,
            'testLevel': self.test_level,
            'userGroupId': self.user_group_id,
            'createTime': self.create_time,
            'engineeringDescription': self.engineering_description,
            'isDeleted': self.is_deleted,
            'engineeringStatus': self.engineering_status,
            'engineeringTemplate': self.engineering_template
        }
