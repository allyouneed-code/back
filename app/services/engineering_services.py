from app.dao.engineering_dao import EngineeringDao

class EngineeringServices:

    @staticmethod
    # 获取列表
    def get_engineering_by_all():
        return EngineeringDao.get_engineering_by_all()

    @staticmethod
    # 创建工程
    def create_engineering(engineering_data):
        try:
            return EngineeringDao.create_engineering(engineering_data)
        except Exception as e:
            # 处理异常，例如记录日志或返回错误信息
            print(f"Error creating engineering: {e}")
            return None