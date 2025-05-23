# 导入数据库实例和模型
from app.extensions import db
from app.models.project import Project

class ProjectDAO:
    @staticmethod
    def get_all_projects():
        """获取所有项目"""
        return Project.query.all()

    @staticmethod
    def get_project_by_id(project_id):
        """根据项目ID获取项目"""
        return Project.query.filter_by(project_id=project_id).first()

    @staticmethod
    def add_project(project_data):
        """添加新项目"""
        new_project = Project(**project_data)
        db.session.add(new_project)
        db.session.commit()
        return new_project

    @staticmethod
    def update_project(project_id, update_data):
        """更新项目信息"""
        project = Project.query.filter_by(project_id=project_id).first()
        if project:
            for key, value in update_data.items():
                setattr(project, key, value)
            db.session.commit()
            return project
        return None

    @staticmethod
    def delete_project(project_id):
        """删除项目"""
        project = Project.query.filter_by(project_id=project_id).first()
        if project:
            db.session.delete(project)
            db.session.commit()
            return True
        return False