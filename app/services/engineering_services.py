from datetime import datetime

from sqlalchemy.exc import SQLAlchemyError

from app.dao.engineering_dao import EngineeringDao
from app.exceptions import ValidationError, BusinessError
from app.extensions import db
from app.utils import Validator, helpers
from app.utils.tools import Tools


class EngineeringServices:

    @staticmethod
    # 获取列表
    def get_engineering_by_all():
        return EngineeringDao.get_engineering_by_all()

    @staticmethod
    # 通过id获取
    def get_engineering_by_id(engineering_id):
        return EngineeringDao.get_engineering_by_id(engineering_id)


    @staticmethod
    # 创建工程
    def create_engineering(engineering_data):

           try:
               # 验证必填字段
               required_fields = ['engineeringName', 'projectId','userGroupId','userId', 'testLevel', 'createTime','endTime']
               missing_field = [field for field in required_fields if field not in engineering_data]
               create_time = datetime.fromisoformat(engineering_data['createTime'].replace('Z', '+08:00')).date()
               end_time = datetime.fromisoformat(engineering_data['endTime'].replace('Z', '+08:00')).date()
               if end_time < create_time:
                   raise ValidationError("结束时间必须晚于开始时间")

               if missing_field:
                   raise ValidationError(f"缺少必填字段: {', '.join(missing_field)}")

               # 验证字段值
               if not Validator.validate_string_length(engineering_data['engineeringName'], min_length=1, max_length=255):
                   raise ValidationError("工程名称长度必须在1-255个字符之间")
               if not isinstance(engineering_data['testLevel'], int) or not (0 <= engineering_data['testLevel'] <= 2):
                   raise ValidationError("测试级别必须是0、1或2")
               if not engineering_data['userGroupId']:
                   raise ValidationError("所属团队标识不能为空")
               # 检查工程名称是否已存在
               if EngineeringDao.get_engineering_by_name(engineering_data['engineeringName']):
                   raise BusinessError("工程名称已存在")

               # 设置默认值
               engineering_data['engineeringStatus'] = engineering_data.get('engineeringStatus', 0)  # 默认为进行中
               engineering_data['isDeleted'] = engineering_data.get('isDeleted', 0)  # 默认为未删除

               # engineering的id和engineering_id
               engineering_data["id"] = helpers.Helper.generate_uuid()
               engineering_data["engineeringId"] = Tools.generate_id("GC")

               new_engineering = EngineeringDao.create_engineering(engineering_data)  # 调用 DAO 层方法
               return new_engineering.to_dict()  # 返回转换后的字典
           except SQLAlchemyError as e:
               db.session.rollback()
               raise e
           except ValidationError as e:
               db.session.rollback()
               raise e
           except BusinessError as e:
               db.session.rollback()
               raise e

    @staticmethod
    # 更新工程
    def update_engineering(engineering_id, updated_data):
        try:
            # 1. 查询是否存在
            engineering = EngineeringDao.get_engineering_by_id(engineering_id)
            if not engineering or engineering.is_deleted:
                raise BusinessError("要更新的工程不存在")

            # 2. 字段验证（根据需要更新的字段来判断）
            if 'engineering_name' in updated_data:
                if not updated_data['engineering_name']:
                    raise ValidationError("工程名称不能为空")
                # 检查是否重名（排除自身）
                existing = EngineeringDao.get_engineering_by_name(updated_data['engineering_name'])
                if existing and existing.engineering_id != engineering_id:
                    raise BusinessError("工程名称已存在")

            if 'user_group_id' in updated_data and not updated_data['user_group_id']:
                raise ValidationError("所属团队标识不能为空")

            # 3. 调用 DAO 层更新方法
            updated_engineering = EngineeringDao.update_engineering(engineering_id, updated_data)

            return updated_engineering.to_dict()

        except SQLAlchemyError as e:
            db.session.rollback()
            raise e
        except ValidationError as e:
            db.session.rollback()
            raise e
        except BusinessError as e:
            db.session.rollback()
            raise e

    @staticmethod
    def delete_engineering(engineering_id):
    # 软删除工程
        return EngineeringDao.delete_engineering(engineering_id)

    @staticmethod
    # def fetch_project_engineerings():
    #     try:
    #         rows = EngineeringDao.get_all_active_project_engineerings()
    #         return [
    #             {
    #                 "project_id": r.project_id,
    #                 "project_name": r.project_name,
    #                 "project_description": r.project_description,
    #                 "start_time": r.start_time,
    #                 "project_end_time": r.project_end_time,
    #                 "project_status": r.project_status,
    #                 "project_template": r.project_template,
    #                 "engineering_id": r.engineering_id,
    #                 "engineering_name": r.engineering_name,
    #                 "test_level": r.test_level,
    #                 "user_id": r.user_id,
    #                 "user_group_id": r.user_group_id,
    #                 "create_time": r.create_time,
    #                 "engineering_end_time": r.engineering_end_time,
    #                 "engineering_description": r.engineering_description,
    #                 "engineering_status": r.engineering_status,
    #             }
    #             for r in rows
    #         ]
    #     except ValueError as e:
    #         # 这里你可以打日志或抛出到更上层
    #         print(str(e))
    #         return []
    def fetch_project_engineerings():
            """
            获取所有活跃的项目和工程信息，并以树形结构返回
            :return: 树形结构的项目和工程数据
            """
            try:
                # 调用 DAO 层的方法获取数据
                data = EngineeringDao.get_all_active_project_engineerings()

                # 在这里可以添加额外的逻辑处理
                # 例如：过滤、排序、添加额外的字段等

                # 返回处理后的数据
                return data
            except Exception as e:
                # 处理异常，可以记录日志或抛出自定义异常
                raise ValueError(f"获取项目和工程数据失败: {str(e)}")