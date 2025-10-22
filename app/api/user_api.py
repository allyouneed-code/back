from flask import request
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity

from app.services.user_services import UserServices
from app.utils.response import ApiResponse
from app.extensions import api
from flask_restx import Resource, reqparse,fields
from app.middleware.auth import register_permission
from app.services.user_services import UserServices

# 创建命名空间
user_ns = api.namespace('users', description='用户相关操作')

# 创建登录参数解析器
login_parser = reqparse.RequestParser()
login_parser.add_argument('loginName', type=str, required=True, help='登录名')
login_parser.add_argument('password', type=str, required=True, help='密码')

# 定义user模型类，用于swagger文档
user_model = user_ns.model('User', {
    'userName': fields.String(required=True, description='用户名'),
    'loginName': fields.String(required=True, description='登录名'),
    'password': fields.String(required=True, description='密码')
})

@user_ns.route('')
class UserListResource(Resource):
    @user_ns.doc('get_users')
    @user_ns.response(200, '成功')

    def get(self):
        """获取用户列表"""
        users = UserServices.get_all_users()
        return ApiResponse.success([user.to_dict() for user in users])

    @user_ns.doc('create_user')
    @user_ns.response(200, '更新成功')
    @user_ns.response(404, '用户未找到')
    @user_ns.response(400, '请求错误')
    @user_ns.response(401, '未登录')
    @user_ns.response(403, '未授权')
    @user_ns.expect(user_model)
    @register_permission('PERM_USER_ADD',0,"新增用户")
    def post(self):
        """创建新用户"""
        data = request.get_json()
        user = UserServices.create_user(data)
        return ApiResponse.success(user.to_dict())

@user_ns.route('/<user_id>')
@user_ns.doc(params={'user_id': '用户ID'})
class UserResource(Resource):
    @user_ns.doc('get_user')
    @user_ns.response(200, '成功')
    @user_ns.response(404, '用户未找到')
    @register_permission('PERM_USER_FIND',3, "查找用户")
    def get(self, user_id):
        """获取指定用户信息"""
        user = UserServices.get_user_by_id(user_id)
        if user:
            return ApiResponse.success(user.to_dict())
        return ApiResponse.error({"msg": "User not found"})

    @user_ns.doc('update_user')
    @user_ns.response(200, '更新成功')
    @user_ns.response(404, '用户未找到')
    @user_ns.response(400, '请求错误')
    @user_ns.response(401, '未登录')
    @user_ns.response(403, '未授权')
    def put(self, user_id):
        """更新用户信息"""
        data = request.get_json()
        user = UserServices.update_user(user_id, data)
        if user:
            return ApiResponse.success(user.to_dict())
        return ApiResponse.error({"msg": "User not found"})

    @user_ns.doc('delete_user')
    @user_ns.response(200, '删除成功')
    @user_ns.response(404, '用户未找到')
    def delete(self, user_id):
        """删除用户"""
        if UserServices.delete_user(user_id):
            return ApiResponse.success({"msg": "User deleted successfully"})
        return ApiResponse.error({"msg": "User not found"})

@user_ns.route('/auth')
class AuthResource(Resource):
    @user_ns.doc('login')
    @user_ns.expect(login_parser)
    def post(self):
        """用户登录"""
        args = login_parser.parse_args()
        user = UserServices.authenticate(args.loginName, args.password)
        if user:
            access_token = create_access_token(identity=user.user_id)
            refresh_token = create_refresh_token(identity=user.user_id)
            rp = UserServices.get_user_roles_and_permissions(user.user_id)
            return ApiResponse.success({
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': user.to_dict(),
                'roles': rp['roles'],
                'permissions': rp['permissions']
            })
        return ApiResponse.error({"msg": "用户名或密码错误"})

    @user_ns.doc('refresh')
    @jwt_required(refresh=True)
    def put(self):
        """刷新访问令牌"""
        current_user = get_jwt_identity()
        access_token = create_access_token(identity=current_user)
        return ApiResponse.success({'access_token': access_token})