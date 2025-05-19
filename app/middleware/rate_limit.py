from functools import wraps
from flask import request, g
from ..exceptions.auth import RateLimitError
from ..utils.helpers import Helper

class RateLimiter:
    """限流器"""
    def __init__(self, max_requests, time_window):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = {}

    def is_allowed(self, key):
        """检查请求是否允许"""
        now = Helper.get_current_timestamp()
        if key not in self.requests:
            self.requests[key] = []

        # 清理过期的请求记录
        self.requests[key] = [
            ts for ts in self.requests[key]
            if now - ts < self.time_window
        ]

        # 检查是否超过限制
        if len(self.requests[key]) >= self.max_requests:
            return False

        # 记录新请求
        self.requests[key].append(now)
        return True

# 创建限流器实例
limiter = RateLimiter(max_requests=100, time_window=60)  # 每分钟100次请求

def rate_limit(f):
    """限流装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        # 获取客户端标识
        client_id = request.remote_addr

        # 检查是否超过限制
        if not limiter.is_allowed(client_id):
            raise RateLimitError('Too many requests')

        return f(*args, **kwargs)
    return decorated 