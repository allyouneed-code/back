from flask import jsonify, request

from app.exceptions import DatabaseError
from app.services.project_services import ProjectService
from app.utils.response import ApiResponse
from app.extensions import api
from flask_restx import Resource
from app.middleware.auth import login_required
from app.middleware.request_logging import log_action
# 创建命名空间
project_ns = api.namespace('projects', description='项目相关操作')

@project_ns.route('')
class ProjectListResource(Resource):
    @login_required
    @project_ns.doc('get_projects')
    @project_ns.response(200, '成功')
    @login_required
    def get(self):
        """获取项目列表"""
        projects = ProjectService.get_all_projects()
        return ApiResponse.success([project for project in projects])

    @login_required
    @project_ns.doc(description="创建项目")
    @project_ns.response(201, '创建成功')
    @project_ns.response(400, '请求参数错误')
    @log_action(module="项目管理", content_func=lambda: f" 新增了项目：{request.get_json()['projectName']}")
    def post(self):
        """创建新项目（接口方法描述）"""
        data = request.get_json()
        print(data)
        project = ProjectService.add_project(data)
        return ApiResponse.success(project.to_dict(),"创建成功")

@project_ns.route('/<project_id>')
@project_ns.doc(params={'project_id': '项目ID'})
class ProjectResource(Resource):
    @login_required
    @project_ns.doc('get_project')
    @project_ns.response(200, '成功')
    @project_ns.response(404, '项目未找到')
    def get(self, project_id):
        """获取指定项目信息"""
        project = ProjectService.get_project_by_id(project_id)
        if project:
            return ApiResponse.success(project.to_dict(), "项目已找到")
        return ApiResponse.error({"msg": "Project not found"})

    @login_required
    @project_ns.doc('update_project')
    @project_ns.response(200, '更新成功')
    @project_ns.response(404, '项目未找到')
    @project_ns.response(400, '请求错误')
    def put(self, project_id):
        """更新项目信息"""
        data = request.get_json()
        project = ProjectService.update_project(project_id, data)
        if project:
            return ApiResponse.success(project.to_dict())
        return ApiResponse.error({"msg": "Project not found"})

    @login_required
    @project_ns.doc('delete_project')
    @project_ns.response(200, '删除成功')
    @project_ns.response(404, '项目未找到')
    @project_ns.response(400, '项目存在关联工程')
    def delete(self, project_id):
        """删除项目"""
        success, message = ProjectService.delete_project(project_id)
        if success:
            return ApiResponse.success({"msg": message})
        return ApiResponse.error({"msg": message})

