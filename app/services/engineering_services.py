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
    def create_engineering(engineering_data):
        # 创建工程
           try:
               # 验证必填字段
               required_fields = ['engineering_id', 'project_id', 'user_id', 'engineering_name', 'test_level', 'user_group_id', 'engineering_template']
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
               if not engineering_data['engineering_template']:
                   raise ValidationError("工程模板不能为空")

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
