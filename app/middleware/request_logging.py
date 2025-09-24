import uuid
from functools import wraps
from flask import request, session
from datetime import datetime

from flask_jwt_extended import get_jwt_identity

from app.models.log import Log
from app.extensions import db
from app.utils.tools import Tools


def log_action(module, content_func=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user_id = get_jwt_identity() or 0
            ip_address = request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown')
            operation_time = datetime.now()

            result_status = 1
            content = None
            try:
                response = f(*args, **kwargs)
                # 判断接口调用是否失败
                if isinstance(response, dict):
                    if response.get("code") not in [0, 200]:
                        result_status = 0
                    # 这里构造日志内容，拼接content_func返回的内容和接口msg
                    base_content = content_func() if callable(content_func) else (content_func or f.__name__)
                    msg = response.get("msg", "")
                    content = f"{base_content}，返回信息：{msg}"
                else:
                    # 如果response不是dict，直接用content_func或函数名
                    content = content_func() if callable(content_func) else (content_func or f.__name__)
                return response
            except Exception as e:
                result_status = 0
                # 异常时，日志内容记录异常信息
                base_content = content_func() if callable(content_func) else (content_func or f.__name__)
                content = f"{base_content}，异常信息：{str(e)}"
                raise
            finally:
                # 确保content不为空
                if not content:
                    content = content_func() if callable(content_func) else (content_func or f.__name__)

                log = Log(
                    id=str(uuid.uuid4()),
                    log_id=Tools.generate_id('RZ'),
                    user_id=user_id,
                    operation_model=module,
                    operation_content=content,
                    ip_address=ip_address,
                    operation_time=operation_time,
                    result_status=result_status
                )
                db.session.add(log)
                db.session.commit()

        return wrapper
    return decorator
