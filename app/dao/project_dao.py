# 导入数据库实例和模型
from app.extensions import db
from app.models.project import Project
from app.exceptions import DatabaseError
from sqlalchemy.exc import SQLAlchemyError

class ProjectDAO:
    @staticmethod
    def get_all_projects():
        """获取所有项目"""
        try:
            projects = Project.query.filter_by(is_deleted=0).all()
            return projects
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
            new_project = Project(
                id=project_data["id"],
                user_id=project_data['isDeleted'],
                login_name=user.get('loginName'),
                user_name=user.get('userName'),
                create_time=datetime.now(),
                update_time=datetime.now()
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
            if project:
                for key, value in update_data.items():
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
            from app.models.engineering import Engineering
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