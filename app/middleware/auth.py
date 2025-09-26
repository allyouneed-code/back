import uuid
from functools import wraps
from flask import g, request, current_app
from sqlalchemy.exc import SQLAlchemyError
from app.extensions import api
from ..exceptions.custom_exceptions import AuthenticationError, AuthorizationError
from ..models.user import User
from ..utils.helpers import Helper
from app.extensions import db
from app.models.permission import Permission
from app.models.role_permission_connection import RolePermissionConnection
from app.models.user_role_connection import UserRoleConnection
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
import os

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
            
            # 在开发环境中检查是否为测试token
            if current_app.config['ENV'] == 'development' and token == current_app.config['TEST_TOKEN']:
                g.user = {
                    'id': 1,
                    'user_id': 'test_user_id',
                    'username': 'test_user',
                    'role': 'admin'
                }
                # 不在 try 内调用视图函数，避免捕获业务异常
                pass
            
            # 正常token验证逻辑
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if not user:
                raise AuthenticationError('用户不存在')
            g.user = user
            
        except Exception as e:
            raise AuthenticationError(f'Invalid token: {str(e)}')

        return f(*args, **kwargs)
    return decorated

def require_permission(permission_id):
    """权限验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                auth_header = request.headers.get('Authorization')
                if not auth_header:
                    raise AuthorizationError('Missing authorization header')

                # 解析token
                token = auth_header.split(' ')[1]
                
                # 检查是否为测试token
                if token == current_app.config['TEST_TOKEN']:
                    # 测试token默认拥有所有权限
                    # 不在 try 内调用视图函数，避免捕获业务异常
                    pass
                
                # 正常token验证逻辑
                verify_jwt_in_request()
                user_id = get_jwt_identity()
                
                # 获取用户的所有角色
                user_roles = UserRoleConnection.query.filter_by(user_id=user_id).all()
                role_ids = [ur.role_id for ur in user_roles]
                
                # 获取权限信息
                permission = Permission.query.filter_by(permission_id=permission_id).first()
                if not permission:
                    raise AuthorizationError(f"权限 {permission_id} 不存在")
                
                # 检查用户角色是否有该权限
                has_permission = RolePermissionConnection.query.filter(
                    RolePermissionConnection.role_id.in_(role_ids),
                    RolePermissionConnection.permission_id == permission.permission_id
                ).first()
                
                if not has_permission:
                    raise AuthorizationError(f"没有 {permission.permission_name} 权限")
                
                # 不在 try 内调用视图函数，避免捕获业务异常
                pass
            except Exception as e:
                raise AuthorizationError(str(e))
            # 只有通过权限检查后，才执行视图函数（在 try/except 之外）
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                raise AuthenticationError('Missing authorization header')

            # 解析token
            token = auth_header.split(' ')[1]
            
            # 检查是否为测试token
            if token == current_app.config['TEST_TOKEN']:
                g.user = {
                    'id': 1,
                    'user_id': 'test_user_id',
                    'username': 'test_user',
                    'role': 'admin'
                }
                # 不在 try 内调用视图函数，避免捕获业务异常
                pass
            
            # 正常token验证逻辑
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.filter_by(user_id=user_id).first()
            
            if not user:
                raise AuthenticationError('用户不存在')
            
            g.user = user
        except Exception as e:
            raise AuthenticationError(str(e))
        # 在 try/except 之外执行视图函数，保留业务异常原始状态码
        return f(*args, **kwargs)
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


# 存储所有需要注册的权限信息
_permissions_to_register = []


def register_permission(permission_id, opt_type, description=None):
    """
    注册接口权限的装饰器
    :param permission_id:
    :param opt_type: 操作类型(0:增,1:删，2:改，3：查)
    :param description: 权限描述
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            return f(*args, **kwargs)

        # 存储函数信息，等待应用初始化完成后处理
        _permissions_to_register.append({
            'function': f,
            'permission_id': permission_id,
            'opt_type': opt_type,
            'description': description
        })
        # print(f"注册权限装饰器: {f.__name__}, 类型: {opt_type}, 描述: {description}")

        return decorated_function

    return decorator


def init_permissions(app):
    """
    初始化所有已注册的权限
    :param app: Flask应用实例
    """
    with app.app_context():
        try:
            # print(f"开始初始化权限，待处理数量: {len(_permissions_to_register)}")
            # app.logger.info(f"开始初始化权限，待处理数量: {len(_permissions_to_register)}")

            # 提取所有已注册路由和资源信息
            routes = []
            for ns in api.namespaces:
                for resource_route in ns.resources:
                    resource_cls = resource_route.resource
                    urls = resource_route.urls  # ['/'] 或 ['/some-path']

                    class_name = resource_cls.__name__ if hasattr(resource_cls,
                                                                  '__name__') else resource_cls.__class__.__name__

                    methods = []
                    for method in ['get', 'post', 'put', 'delete']:
                        if hasattr(resource_cls, method):
                            methods.append(method.upper())

                    for url in urls:
                        # 构建完整路径：namespace path + route url
                        full_path = f"{ns.path.rstrip('/')}{url}".replace('//', '/')
                        routes.append({
                            'class_name': class_name,
                            'methods': methods,
                            'route': full_path.rstrip('/')
                        })

            # print("提取到的所有路由：")
            # for route in routes:
            #     print(f"- 路由: {route['route']} | 方法: {route['methods']} | 类: {route['class_name']}")

            # 遍历权限注册列表
            for permission_info in _permissions_to_register:
                f = permission_info['function']
                opt_type = permission_info['opt_type']
                description = permission_info['description']
                permission_id = permission_info['permission_id']

                method_name = f.__name__
                class_name = f.__qualname__.split('.')[0]

                # print(f"处理函数: {method_name}, 类名: {class_name}")
                # app.logger.info(f"处理函数: {method_name}, 类名: {class_name}")

                matched = False
                for route_info in routes:
                    if (
                            method_name.upper() in route_info['methods'] and
                            route_info['class_name'] == class_name
                    ):
                        matched = True
                        route = route_info['route']
                        permission_id = permission_id
                        # print(f"找到匹配的路由: {route}，权限ID: {permission_id}")
                        # app.logger.info(f"找到匹配的路由: {route}，权限ID: {permission_id}")

                        # 检查数据库中是否已有该权限
                        existing_permission = Permission.query.filter_by(permission_id=permission_id).first()
                        if not existing_permission:
                            new_permission = Permission(
                                id=str(uuid.uuid4()),
                                permission_id=permission_id,
                                permission_name=description if description else f"{method_name.upper()} {route}权限",
                                description=description + "权限" or f"访问 {route} 接口",
                                opt_type=opt_type,
                                inter_route=route,
                                resource_route=route
                            )
                            db.session.add(new_permission)
                            # print(f"添加新权限: {permission_id}")
                            # app.logger.info(f"添加新权限: {permission_id}")
                        else:
                            pass
                            # print(f"权限已存在: {permission_id}")
                            # app.logger.info(f"权限已存在: {permission_id}")
                        break

                if not matched:
                    pass
                    # print(f"警告: 未找到匹配的路由: {method_name} ({class_name})")
                    # app.logger.warning(f"未找到匹配的路由: {method_name} ({class_name})")

            # 提交事务
            db.session.commit()
            # print("权限初始化完成，数据库事务已提交")
            # app.logger.info("权限初始化完成，数据库事务已提交")

        except SQLAlchemyError as e:
            # print(f"权限初始化失败: {str(e)}")
            # app.logger.error(f"权限初始化失败: {str(e)}")
            db.session.rollback()
        except Exception as e:
            # print(f"权限初始化过程出错: {str(e)}")
            # app.logger.error(f"权限初始化过程出错: {str(e)}")
            db.session.rollback()