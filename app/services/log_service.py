from app.exceptions.custom_exceptions import BusinessError
from datetime import datetime
from app.dao.log_dao import LogsDao

class LogsServices:
    @staticmethod
    def get_all_logs():
        """获取所有日志消息"""
        return LogsDao.get_all_logs()