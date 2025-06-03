from sqlalchemy.exc import SQLAlchemyError

from app.dao.engineering_dao import EngineeringDao
from app.exceptions import ValidationError, BusinessError
from app.extensions import db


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
               required_fields = ['engineering_name', 'project_id','user_group_id','user_id', 'test_level', 'create_time','end_time']
               missing_field = [field for field in required_fields if field not in engineering_data]
               if missing_field:
                   raise ValidationError(f"缺少必填字段: {', '.join(missing_field)}")

               # 验证字段值
               if not engineering_data['engineering_name']:
                   raise ValidationError("工程名称不能为空")
               if not isinstance(engineering_data['test_level'], int) or not (0 <= engineering_data['test_level'] <= 2):
                   raise ValidationError("测试级别必须是0、1或2")
               if not engineering_data['user_group_id']:
                   raise ValidationError("所属团队标识不能为空")


               # 检查工程名称是否已存在
               if EngineeringDao.get_engineering_by_name(engineering_data['engineering_name']):
                   raise BusinessError("工程名称已存在")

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
