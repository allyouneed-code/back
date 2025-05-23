from functools import wraps
from flask import request, g
from ..exceptions.custom_exceptions import AuthenticationError, AuthorizationError
from ..utils.helpers import Helper

def require_auth(f):
    """认证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            raise AuthenticationError('Missing authorization header')

        try:
            # 解析token
            token = auth_header.split(' ')[1]
            # TODO: 实现token验证逻辑
            # payload = verify_token(token)
            # g.user = payload

            # 临时模拟用户信息
            g.user = {
                'id': 1,
                'username': 'test_user',
                'role': 'user'
            }
        except Exception as e:
            raise AuthenticationError(f'Invalid token: {str(e)}')

        return f(*args, **kwargs)
    return decorated

def require_roles(*roles):
    """角色验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(g, 'user'):
                raise AuthenticationError('User not authenticated')

            if g.user.get('role') not in roles:
                raise AuthorizationError('Insufficient permissions')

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

            # TODO: 实现权限验证逻辑
            # user_permissions = get_user_permissions(g.user['id'])
            # if not all(p in user_permissions for p in permissions):
            #     raise AuthorizationError('Insufficient permissions')

            return f(*args, **kwargs)
        return decorated
    return decorator

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            g.user_id = get_jwt_identity()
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
                g.user_id = get_jwt_identity()
                # 这里需要根据您的用户模型来实现角色验证
                # 例如：user = User.query.get(g.user_id)
                # if user.role not in roles:
                #     raise AuthorizationError("没有足够的权限")
                return f(*args, **kwargs)
            except Exception as e:
                raise AuthorizationError(str(e))
        return decorated_function
    return decorator

def admin_required(f):
    """管理员权限验证装饰器"""
    return role_required(['admin'])(f) 