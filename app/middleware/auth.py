from functools import wraps
from flask import g
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from ..exceptions.custom_exceptions import AuthenticationError, AuthorizationError
from ..models.user import User

def require_roles(*roles):
    """角色验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(g, 'user'):
                raise AuthenticationError('User not authenticated')

            user = g.user
            if not user.role or user.role not in roles:
                raise AuthorizationError('Insufficient role permissions')

            return f(*args, **kwargs)
        return decorated
    return decorator

def require_permissions(*permissions):
    """权限验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(g, 'user'):
                raise AuthenticationError('User not authenticated')

            user = g.user
            user_permissions = user.get_permissions()
            
            if not all(p in user_permissions for p in permissions):
                raise AuthorizationError('Insufficient permissions')

            return f(*args, **kwargs)
        return decorated
    return decorator

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.filter(User.user_id == user_id).first()
            
            if not user:
                raise AuthenticationError('User not found')
            
            if not user.is_active:
                raise AuthenticationError('User is inactive')
            
            g.user = user
            return f(*args, **kwargs)
        except Exception as e:
            raise AuthenticationError(str(e))
    return decorated_function

def role_required(roles):
    """角色验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                verify_jwt_in_request()
                user_id = get_jwt_identity()
                user = User.query.get(user_id)
                
                if not user:
                    raise AuthenticationError('User not found')
                
                if not user.is_active:
                    raise AuthenticationError('User is inactive')
                
                if not user.role or user.role not in roles:
                    raise AuthorizationError('Insufficient role permissions')
                
                g.user = user
                return f(*args, **kwargs)
            except Exception as e:
                raise AuthorizationError(str(e))
        return decorated_function
    return decorator

def admin_required(f):
    """管理员权限验证装饰器"""
    return role_required(['admin'])(f)

def get_current_user():
    """获取当前用户"""
    if not hasattr(g, 'user'):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if user and user.is_active:
                g.user = user
            else:
                g.user = None
        except:
            g.user = None
    return g.user 