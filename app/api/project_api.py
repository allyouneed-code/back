from flask import jsonify, request

from app.exceptions import DatabaseError
from app.services.project_services import ProjectService
from app.utils.response import ApiResponse
from app.extensions import api
from flask_restx import Resource
from app.middleware.auth import login_required

# 创建命名空间
project_ns = api.namespace('projects', description='项目相关操作')

@project_ns.route('')
class ProjectListResource(Resource):
    @project_ns.doc('get_projects')
    @project_ns.response(200, '成功')
    def get(self):
        """获取项目列表"""
        projects = ProjectService.get_all_projects()
        return ApiResponse.success([project.to_dict() for project in projects])

    @project_ns.doc(description="创建项目")
    @project_ns.response(201, '创建成功')
    @project_ns.response(400, '请求参数错误')
    def post(self):
        """创建新项目（接口方法描述）"""
        data = request.get_json()
        project = ProjectService.add_project(data)
        return ApiResponse.success(project.to_dict(),"创建成功")

@project_ns.route('/<project_id>')
@project_ns.doc(params={'project_id': '项目ID'})
class ProjectResource(Resource):
    @project_ns.doc('get_project')
    @project_ns.response(200, '成功')
    @project_ns.response(404, '项目未找到')
    def get(self, project_id):
        """获取指定项目信息"""
        project = ProjectService.get_project_by_id(project_id)
        if project:
            return ApiResponse.success(project.to_dict(), "项目已找到")
        return ApiResponse.error({"msg": "Project not found"})

    @project_ns.doc('update_project')
    @project_ns.response(200, '更新成功')
    @project_ns.response(404, '项目未找到')
    @project_ns.response(400, '请求错误')
    def put(self, project_id):
        """更新项目信息"""
        data = request.get_json()
        print("前端返回的项目数据",data)
        project = ProjectService.update_project(project_id, data)
        if project:
            return ApiResponse.success(project.to_dict())
        return ApiResponse.error({"msg": "Project not found"})

    @project_ns.doc('delete_project')
    @project_ns.response(200, '删除成功')
    @project_ns.response(404, '项目未找到')
    @project_ns.response(400, '项目存在关联工程')
    def delete(self, project_id):
        """删除项目"""
        success, message = ProjectService.delete_project(project_id)
        if success:
            print(ApiResponse.success)
            return ApiResponse.success({"msg": message})
        return ApiResponse.error({"msg": message})

    @project_ns.route('/<project_id>/engineerings')
    class ProjectEngineeringResource(Resource):
        @project_ns.doc('get_project_engineerings')
        @project_ns.response(200, '成功')
        @project_ns.response(404, '项目未找到')
        def get(self, project_id):
            """获取项目下的所有工程"""
            try:
                engineerings = ProjectService.get_engineerings_by_project_id(project_id)
                if engineerings:
                    return ApiResponse.success([engineering.to_dict() for engineering in engineerings])
                return ApiResponse.error({"msg": "未找到相关工程"})
            except DatabaseError as e:
                return ApiResponse.error({"msg": str(e)})