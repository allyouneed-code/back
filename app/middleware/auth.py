from functools import wraps
from flask import g, request
from ..exceptions.custom_exceptions import AuthenticationError, AuthorizationError
from ..models.user import User
from ..utils.helpers import Helper
from app.extensions import db
from app.models.permission import Permission
from app.models.role_permission_connection import RolePermissionConnection
from app.models.user_role_connection import UserRoleConnection
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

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

def require_permission(permission_name):
    """权限验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # 验证JWT token
                verify_jwt_in_request()
                user_id = get_jwt_identity()
                
                # 获取用户的所有角色
                user_roles = UserRoleConnection.query.filter_by(user_id=user_id).all()
                role_ids = [ur.role_id for ur in user_roles]
                
                # 获取权限信息
                permission = Permission.query.filter_by(permission_name=permission_name).first()
                if not permission:
                    raise AuthorizationError(f"权限 {permission_name} 不存在")
                
                # 检查用户角色是否有该权限
                has_permission = RolePermissionConnection.query.filter(
                    RolePermissionConnection.role_id.in_(role_ids),
                    RolePermissionConnection.permission_id == permission.permission_id
                ).first()
                
                if not has_permission:
                    raise AuthorizationError(f"没有 {permission_name} 权限")
                
                return f(*args, **kwargs)
            except Exception as e:
                raise AuthorizationError(str(e))
        return decorated_function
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
            
            g.user = user
            return f(*args, **kwargs)
        except Exception as e:
            raise AuthenticationError(str(e))
    return decorated_function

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