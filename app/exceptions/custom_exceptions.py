from typing import Any, Dict, Optional

class BaseError(Exception):
    """基础异常类"""
    def __init__(self, message: str, code: int = 500, data: Optional[Dict[str, Any]] = None):
        self.message = message
        self.code = code
        self.data = data or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'error': self.__class__.__name__,
            'message': self.message,
            'code': self.code,
            'data': self.data
        }

class ValidationError(BaseError):
    """验证错误"""
    def __init__(self, message: str, data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=400, data=data)

class AuthenticationError(BaseError):
    """认证错误"""
    def __init__(self, message: str = "认证失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=401, data=data)

class AuthorizationError(BaseError):
    """授权错误"""
    def __init__(self, message: str = "没有权限执行此操作", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=403, data=data)

class NotFoundError(BaseError):
    """资源不存在错误"""
    def __init__(self, message: str = "请求的资源不存在", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=404, data=data)

class BusinessError(BaseError):
    """业务逻辑错误"""
    def __init__(self, message: str, code: int = 400, data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=code, data=data)

class DatabaseError(BaseError):
    """数据库错误"""
    def __init__(self, message: str = "数据库操作失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=500, data=data)

class ExternalServiceError(BaseError):
    """外部服务错误"""
    def __init__(self, message: str = "外部服务调用失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=502, data=data)

class RateLimitError(BaseError):
    """请求频率限制错误"""
    def __init__(self, message: str = "请求过于频繁，请稍后再试", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=429, data=data)

class FileUploadError(BaseError):
    """文件上传错误"""
    def __init__(self, message: str = "文件上传失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=400, data=data)

class ConfigurationError(BaseError):
    """配置错误"""
    def __init__(self, message: str = "配置错误", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=500, data=data)

class CacheError(BaseError):
    """缓存错误"""
    def __init__(self, message: str = "缓存操作失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=500, data=data)

class NetworkError(BaseError):
    """网络错误"""
    def __init__(self, message: str = "网络请求失败", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=503, data=data)

class TimeoutError(BaseError):
    """超时错误"""
    def __init__(self, message: str = "请求超时", data: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code=504, data=data)
