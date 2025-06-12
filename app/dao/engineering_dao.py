import uuid
from datetime import datetime

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.engineering import Engineering
from app.models.project import Project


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
        # new_id = str(uuid.uuid4())
        # engineering_id = str(uuid.uuid4())
        new_engineering = Engineering(
            # id =Tools.generate_id(PROJECT_ID),
            id=engineering_data['id'],
            engineering_id=engineering_data['engineeringId'],
            project_id=engineering_data['projectId'],
            user_id=engineering_data['userId'],
            engineering_name=engineering_data['engineeringName'],
            test_level=engineering_data['testLevel'],
            user_group_id=engineering_data['userGroupId'],
            create_time=engineering_data['createTime'],
            end_time=engineering_data['endTime'],
            engineering_description=engineering_data['engineeringDescription'],
            engineering_status=engineering_data['engineeringStatus'],
            is_deleted=engineering_data.get('isDeleted', 0)  # 提供默认值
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
        return Engineering.query.filter(Engineering.engineering_name==engineering_name,Engineering.is_deleted==0).first()

    @staticmethod
    def get_engineering_by_id(engineering_id):
        # 根据工程id获取工程
        return Engineering.query.filter(Engineering.engineering_id==engineering_id,Engineering.is_deleted==0).first()

    @staticmethod
    def update_engineering(engineering_id, data):
        # 更新工程
        data1 = Engineering.query.filter(Engineering.engineering_id == engineering_id).first()
        if not data1:
            raise ValueError(f"未找到工程，engineering_id: {engineering_id}")

        try:
            # 更新字段（仅当字段存在于 data 中时才更新）
            if 'engineeringName' in data:
                data1.engineering_name = data['engineeringName']
            if 'userGroupId' in data:
                data1.user_group_id = data['userGroupId']
            if 'createTime' in data:
                try:
                    data1.create_time = datetime.strptime(data['createTime'], '%Y-%m-%d')
                except ValueError:
                    raise ValueError("日期格式错误，应为 'YYYY-MM-DD'")
            if 'endTime' in data:
                try:
                    data1.end_time = datetime.strptime(data['endTime'], '%Y-%m-%d')
                except ValueError:
                    raise ValueError("日期格式错误，应为 'YYYY-MM-DD'")
            if 'engineeringDescription' in data:
                data1.engineering_description = data['engineeringDescription']

            # 可选：更新操作用户、时间等审计字段（如果有）
            # data1.updated_by = data.get('updatedBy')
            # data1.update_time = datetime.now()

            # 提交更改
            db.session.commit()
            db.session.refresh(data1)  # 可选
            return data1
        except SQLAlchemyError as e:
            db.session.rollback()
            raise ValueError("更新失败，可能违反了数据库约束") from e

    @staticmethod
    def delete_engineering(engineering_id):
        # 删除工程
        try:
            # 查询工程
            engineering = Engineering.query.filter(Engineering.engineering_id == engineering_id).first()
            if engineering:
                # 软删除工程
                engineering.is_deleted = 1
                db.session.commit()
                return True
            else:
                return False
        except TypeError as e:
            db.session.rollback()
            raise ValueError(f"删除工程失败: {str(e)}")

    @staticmethod
    def get_all_active_project_engineerings():
        """
        查询项目中的工程信息，并以树形结构返回
        :return: 树形结构的项目和工程数据
        """
        try:
            # 定义查询字段
            query_fields = [
                Project.project_id,
                Project.project_name,
                Project.project_description,
                Project.start_time,
                Project.end_time.label("project_end_time"),
                Project.project_status.label("project_status"),
                Project.project_template,
                Project.user_id.label("pro_user_id"),
                Engineering.engineering_id,
                Engineering.engineering_name,
                Engineering.test_level,
                Engineering.user_id,
                Engineering.user_group_id,
                Engineering.create_time,
                Engineering.end_time.label("engineering_end_time"),
                Engineering.engineering_description,
                Engineering.engineering_status,
            ]

            # 定义过滤条件
            filter_conditions = [
                Project.is_deleted == 0,
                Engineering.is_deleted == 0
            ]

            # 执行查询
            results = db.session.query(*query_fields).join(
                Engineering, Project.project_id == Engineering.project_id
            ).filter(*filter_conditions).all()

            # 将查询结果转换为字典列表
            results = [row._asdict() for row in results]
            print("查询到项目的结果",results)

            # 构建树形结构
            project_dict = {}
            for row in results:
                project_id = row['project_id']
                if project_id not in project_dict:
                    # 如果项目ID不在字典中，初始化项目信息
                    project_dict[project_id] = {
                        "project_id": row['project_id'],
                        "project_name": row['project_name'],
                        "project_description": row['project_description'],
                        "start_time": row['start_time'],
                        "project_end_time": row['project_end_time'],
                        "project_status": row['project_status'],
                        "project_template": row['project_template'],
                        "pro_user_id": row['pro_user_id'],
                        "children": []  # 初始化子工程列表
                    }
                # 将工程信息添加到对应项目的子工程列表中
                project_dict[project_id]["children"].append({
                    "engineering_id": row['engineering_id'],
                    "engineering_name": row['engineering_name'],
                    "test_level": row['test_level'],
                    "user_id": row['user_id'],
                    "user_group_id": row['user_group_id'],
                    "create_time": row['create_time'],
                    "engineering_end_time": row['engineering_end_time'],
                    "engineering_description": row['engineering_description'],
                    "engineering_status": row['engineering_status'],
                })

            # 将字典转换为列表
            tree_data = list(project_dict.values())

            return tree_data
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"查询工程数据失败: {str(e)}")