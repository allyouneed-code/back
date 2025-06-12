# 导入数据库实例和模型
from app.extensions import db
from app.models.project import Project
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError
from app.models.engineering import Engineering
from app.models.user import User

class ProjectDAO:
    @staticmethod
    def get_all_projects():
        """获取所有项目"""
        try:
            projects = db.session.query(
                Project,
                User.user_name
            ).join(
                User,
                Project.user_id == User.user_id
            ).filter(
                Project.is_deleted == 0
            ).all()
            # 将查询结果转换为字典列表
            result = []
            for project, user_name in projects:
                print(type(project))
                project_dict = {
                    "projectId": project.project_id,
                    "projectName": project.project_name,
                    "projectDescription": project.project_description,
                    "startTime": project.start_time,
                    "endTime": project.end_time,
                    "projectStatus": project.project_status,
                    "projectTemplate": project.project_template,
                    "userId": project.user_id,
                    "userName": user_name
                }
                print(type(project_dict))
                result.append(project_dict)
            
            return result
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取项目列表失败: {str(e)}")

    @staticmethod
    def get_project_by_id(project_id):
        """根据项目ID获取项目"""
        try:
            return Project.query.filter_by(project_id=project_id, is_deleted=0).first()
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取项目失败: {str(e)}")

    @staticmethod
    def get_project_by_name(project_name):
        """根据项目名称获取项目"""
        try:
            return Project.query.filter_by(project_name=project_name, is_deleted=0).first()
        except SQLAlchemyError as e:
            raise DatabaseError(f"获取项目失败: {str(e)}")

    @staticmethod
    def add_project(project_data):
        """添加新项目"""
        try:
            # 检查项目名称是否重复
            existing_project = Project.query.filter(
                Project.project_name == project_data["projectName"],
                Project.is_deleted == 0  # 假设 is_deleted 为 0 表示未删除
            ).first()
            if existing_project:
                raise ValueError("项目名称已存在")

            new_project = Project(
                id=project_data["id"],
                user_id=project_data['userId'],
                project_id = project_data["projectId"],
                project_name = project_data["projectName"],
                project_description = project_data["projectDescription"],
                start_time = project_data["startTime"],
                end_time = project_data["endTime"],
                project_status = project_data["projectStatus"],
                is_deleted = project_data["isDeleted"],
                project_template = project_data["projectTemplate"],
            )
            db.session.add(new_project)
            db.session.commit()
            return new_project
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"创建项目失败: {str(e)}")

    @staticmethod
    def update_project(project_id, update_data):
        """更新项目信息"""
        try:
            project = Project.query.filter_by(project_id=project_id, is_deleted=0).first()
            if not project:
                return None  # 项目不存在
            # 检查项目名称是否重复
            existing_project = Project.query.filter(
                Project.project_name == update_data.get('projectName'),
                Project.project_id != project_id
            ).first()
            if existing_project:
                raise ValueError("项目名称已存在")
            if project:
                # 将驼峰式字段名转换为蛇形命名
                converted_data = {
                    'user_id': update_data.get('userId'),
                    'project_name': update_data.get('projectName'),
                    'project_description': update_data.get('projectDescription'),
                    'start_time': update_data.get('startTime'),
                    'end_time': update_data.get('endTime'),
                    'project_template': update_data.get('projectTemplate'),
                }
                # 更新项目信息
                for key, value in converted_data.items():
                    if value is not None:  # 只更新非空值
                        setattr(project, key, value)
                db.session.commit()
                return project
            return None
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"更新项目失败: {str(e)}")

    @staticmethod
    def has_engineering(project_id):
        """检查项目是否有关联工程"""
        try:
            engineering = Engineering.query.filter_by(
                project_id=project_id,
                is_deleted=0
            ).first()
            return engineering is not None
        except SQLAlchemyError as e:
            raise DatabaseError(f"检查项目工程关系失败: {str(e)}")

    @staticmethod
    def delete_project(project_id):
        """删除项目（软删除）"""
        try:
            project = Project.query.filter_by(project_id=project_id, is_deleted=0).first()
            if project:
                project.is_deleted = 1
                db.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            db.session.rollback()
            raise DatabaseError(f"删除项目失败: {str(e)}")