import uuid
from datetime import datetime
from app.extensions import db
from app.models.engineering import Engineering

class EngineeringDao:
    @staticmethod
    # 查询全部已存在工程，显示工程列表
    def get_engineering_by_all():
        data = Engineering.query.filter(Engineering.is_deleted == 0).all()
        engineering_data = [p.to_dict() for p in data]
        print("工程数据为:", engineering_data)
        return engineering_data


    @staticmethod
    def create_engineering(engineering_data):
        """创建新工程"""
        new_id = str(uuid.uuid4())
        engineering_id = str(uuid.uuid4())
        new_engineering = Engineering(
            # id =Tools.generate_id(PROJECT_ID),
            id=new_id,
            engineering_id=engineering_id,
            project_id=engineering_data['project_id'],
            user_id=engineering_data['user_id'],
            engineering_name=engineering_data['engineering_name'],
            test_level=engineering_data['test_level'],
            user_group_id=engineering_data['user_group_id'],
            create_time=datetime.strptime(engineering_data['create_time'], '%Y-%m-%d %H:%M:%S'),
            engineering_description=engineering_data['engineering_description'],
            engineering_status=engineering_data['engineering_status'],
            engineering_template=engineering_data['engineering_template'],
            is_deleted=engineering_data.get('is_deleted', 0)  # 提供默认值
        )
        db.session.add(new_engineering)
        db.session.commit()
        # 刷新
        db.session.refresh(new_engineering)
        return new_engineering  # 返回 Engineering 实例
        # # 封装新增数据返回给前端页面
        # engineering_data = {
        #     "Id": new_engineering.id,
        #     "EngineeringId": new_engineering.engineering_id,
        #     "ProjectId": new_engineering.project_id,
        #     "UserId": new_engineering.user_id,
        #     "EngineeringName": new_engineering.engineering_name,
        #     "TestLevel": new_engineering.test_level,
        #     "CreateTime": new_engineering.create_time.isoformat() if new_engineering.create_time else None,
        #     "EngineeringDescription": new_engineering.engineering_description,
        #     "EngineeringStatus": new_engineering.engineering_status,
        #     "EngineeringTemplate": new_engineering.engineering_template,
        # }
        # return engineering_data

    @staticmethod
    def get_engineering_by_name(engineering_name):
        # 根据工程名称获取工程
        return Engineering.query.filter_by(engineering_name=engineering_name,is_deleted=0).first()