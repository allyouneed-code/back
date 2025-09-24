from app.models.log import Log
from app.extensions import db
from app.models.user import User
from app.utils.helpers import Helper


class LogsDao:
    @staticmethod
    def get_all_logs():
        """获取所有日志及对应用户名"""
        logs = db.session.query(
            Log,
            User.user_name  # 你实际用户名字段叫什么就写什么
        ).outerjoin(User, Log.user_id == User.user_id).all()

        # 整理成字典列表，便于 jsonify 或返回给前端
        result = []
        for log, user_name in logs:
            result.append({
                'logId': log.log_id,
                'userId': log.user_id,
                'userName': user_name or '未知用户',
                'operationModel': log.operation_model,
                'operationContent': log.operation_content,
                'ipAddress': log.ip_address,
                'operationTime': Helper.format_datetime(log.operation_time),
                'resultStatus': log.result_status
            })
        return result