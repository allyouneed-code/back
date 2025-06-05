# 导入DAO层
from app.dao.project_dao import ProjectDAO
from app.exceptions import ValidationError, BusinessError
from app.utils.validators import Validator
from datetime import datetime
from app.utils import helpers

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
        # 验证必填字段
        required_fields = ['projectName', 'startTime', 'endTime', 'userId','projectTemplate']
        missing_field = Validator.validate_required_fields(project_data, required_fields)
        if missing_field:
            raise ValidationError(f"缺少必填字段: {missing_field}")

        # 验证项目名称长度
        if not Validator.validate_string_length(project_data['projectName'], min_length=1, max_length=255):
            raise ValidationError("项目名称长度必须在1-255个字符之间")

        # 验证时间格式和逻辑
        try:
            start_time = datetime.fromisoformat(project_data['startTime'].replace('Z', '+08:00')).date()
            end_time = datetime.fromisoformat(project_data['endTime'].replace('Z', '+08:00')).date()
            if end_time <= start_time:
                raise ValidationError("结束时间必须晚于开始时间")
        except ValueError:
            raise ValidationError("时间格式不正确，请使用ISO格式")

        # 设置默认值
        project_data['projectStatus'] = project_data.get('projectStatus', 0)  # 默认为进行中
        project_data['isDeleted'] = project_data.get('isDeleted', 0)  # 默认为未删除


        # 设置project_Id和id
        project_data["id"] = helpers.Helper.generate_uuid()
        project_data["projectId"] = helpers.Helper.generate_id("GC")

        # 检查项目名称是否已存在
        if ProjectDAO.get_project_by_name(project_data['projectName']):
            raise BusinessError("项目名称已存在")

        return ProjectDAO.add_project(project_data)

    @staticmethod
    def update_project(project_id, update_data):
        """更新项目信息"""
        return ProjectDAO.update_project(project_id, update_data)

    @staticmethod
    def delete_project(project_id):
        """删除项目"""
        # 首先检查项目是否存在
        project = ProjectDAO.get_project_by_id(project_id)
        if not project:
            return False, "项目不存在"

        # 检查是否有关联工程
        if ProjectDAO.has_engineering(project_id):
            return False, "该项目存在关联工程，请先删除工程"

        # 执行删除操作
        if ProjectDAO.delete_project(project_id):
            return True, "删除成功"
        return False, "删除失败"

    @staticmethod
    def get_engineerings_by_project_id(project_id):
        """根据项目ID获取项目下的所有工程"""
        return ProjectDAO.get_engineerings_by_project_id(project_id)