from flask_restx import Resource
from app.extensions import api
from app.services.user_group_services import UserGroupServices
from app.utils.response import ApiResponse

# 定义命名空间，路径前缀为 /group
group_ns = api.namespace('group', description='用户组')

@group_ns.route('')
class GroupListResource(Resource):
    @group_ns.doc('get_all_group')
    @group_ns.response(200, '成功')
    @group_ns.response(400,'请求错误')
    @group_ns.response(401,'未登录')
    @group_ns.response(403,'权限错误')
    @group_ns.response(404, '未找到')
    @group_ns.response(429, '请求过于频繁，请稍后再试')
    @group_ns.response(500, '服务器内部错误')
    # @login_required #登录验证注解
    def get(self):
        """获取所有用户组"""
        # 调用服务层获取数据
        group_list = UserGroupServices.get_user_group()
        # 封装数据返回给前端页面
        if group_list:
            return ApiResponse.success(group_list, "成功返回用户组列表数据")
        return ApiResponse.error("获取数据错误")


@group_ns.route('/<user_group_id>')
@group_ns.doc(params={'user_group_id': '用户组ID'})
class User_by_Group(Resource):
    @group_ns.doc('get_user_group_id')
    @group_ns.response(200, '成功')
    @group_ns.response(404, '失败')
    def get(self, user_group_id):
        """获取指定工程信息"""
        users = UserGroupServices.get_users(user_group_id)
        if users:
            return ApiResponse.success(users,"成功")
        return ApiResponse.error("失败", 404)
