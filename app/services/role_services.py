from app.dao.role_dao import RoleDAO
from app.exceptions import ValidationError, BusinessError
from app.utils import Validator
from datetime import datetime
from app.utils import helpers

class RoleService:
    @staticmethod
    def get_all_roles():
        """获取所有角色"""
        return RoleDAO.get_all_roles()

    @staticmethod
    def get_role_by_id(role_id):
        """根据ID获取角色"""
        return RoleDAO.get_role_by_id(role_id)

    @staticmethod
    def create_role(role_data):
        """创建新角色"""
        required_fields = ['roleName','roleScope']
        missing_field = Validator.validate_required_fields(role_data, required_fields)
        if missing_field:
            raise ValidationError(f"缺少必填字段: {missing_field}")

        # 验证角色名称长度
        if not Validator.validate_string_length(role_data['roleName'], min_length=1, max_length=255):
            raise ValidationError("项目名称长度必须在1-255个字符之间")

        # 验证时间格式和逻辑
        try:
            create_time = datetime.fromisoformat(role_data['createTime'].replace('Z', '+08:00')).date()
            role_data["createTime"]=create_time
        except ValueError:
            raise ValidationError("时间格式不正确，请使用ISO格式")

        # 设置roleId和id
        role_data["id"] = helpers.Helper.generate_uuid()
        role_data["roleId"] = helpers.Helper.generate_id("JS")

        # 检查项目名称是否已存在
        if RoleDAO.get_role_by_name(role_data['roleName']):
            raise BusinessError("角色名称已存在")

        return RoleDAO.create_role_dao(role_data)

    @staticmethod
    def update_role(role_id, role_data):
        """更新角色信息"""
        return RoleDAO.update_role(role_id, role_data)

    @staticmethod
    def delete_role(role_id):
        """删除角色"""
        return RoleDAO.delete_role(role_id)