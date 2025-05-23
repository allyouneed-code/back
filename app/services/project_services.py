# 导入DAO层
from app.dao.project_dao import ProjectDAO

class ProjectService:
    @staticmethod
    def get_all_projects():
        """获取所有项目"""
        return ProjectDAO.get_all_projects()

    @staticmethod
    def get_project_by_id(project_id):
        """根据项目ID获取项目"""
        return ProjectDAO.get_project_by_id(project_id)

    @staticmethod
    def add_project(project_data):
        """添加新项目"""
        return ProjectDAO.add_project(project_data)

    @staticmethod
    def update_project(project_id, update_data):
        """更新项目信息"""
        return ProjectDAO.update_project(project_id, update_data)

    @staticmethod
    def delete_project(project_id):
        """删除项目"""
        return ProjectDAO.delete_project(project_id)