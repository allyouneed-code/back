from flask import jsonify, request, send_file
from app.services.document_services import DocumentService
from app.utils.response import ApiResponse
from app.extensions import api, db
from flask_restx import Resource, Namespace
from app.middleware.auth import login_required, require_permission
import os
from app.models.document import Document

# 创建命名空间
document_ns = Namespace('documents', description='文档管理接口')

@document_ns.route('')
class DocumentList(Resource):
    @require_permission('PERM_DOC_VIEW')
    def get(self):
        """获取文档列表"""
        try:
            # 获取查询参数
            project_id = document_ns.parser().add_argument('project_id', type=str, location='args').parse_args().get('project_id')
            engineering_id = document_ns.parser().add_argument('engineering_id', type=str, location='args').parse_args().get('engineering_id')
            
            # 构建查询
            query = Document.query.filter_by(is_deleted=0)
            
            if project_id:
                query = query.filter_by(project_id=project_id)
            if engineering_id:
                query = query.filter_by(engineering_id=engineering_id)
                
            # 执行查询
            documents = query.all()
            
            return {
                'code': 200,
                'message': 'Success',
                'data': [doc.to_dict() for doc in documents]
            }
            
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取文档列表失败: {str(e)}'
            }, 500

    @document_ns.doc('upload_document')
    @document_ns.response(201, '上传成功')
    @document_ns.response(400, '请求参数错误')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:upload')
    def post(self):
        """上传文档"""
        if 'file' not in request.files:
            return ApiResponse.error("未找到文件", 400)
            
        file = request.files['file']
        if file.filename == '':
            return ApiResponse.error("未选择文件", 400)
            
        document_data = {
            'project_id': request.form.get('project_id'),
            'engineering_id': request.form.get('engineering_id')
        }
        
        try:
            document = DocumentService.upload_document(document_data, file)
            return ApiResponse.success(document.to_dict(), status_code=201)
        except ValueError as e:
            return ApiResponse.error(str(e), 400)
        except Exception as e:
            return ApiResponse.error("上传失败", 500)

@document_ns.route('/<doc_id>')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentResource(Resource):
    @document_ns.doc('get_document')
    @document_ns.response(200, '成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:read')
    def get(self, doc_id):
        """获取指定文档信息"""
        document = DocumentService.get_document_by_id(doc_id)
        if document:
            return ApiResponse.success(document.to_dict())
        return ApiResponse.error("文档未找到", 404)

    @document_ns.doc('update_document')
    @document_ns.response(200, '更新成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:update')
    def put(self, doc_id):
        """更新文档信息"""
        data = request.get_json()
        document = DocumentService.update_document(doc_id, data)
        if document:
            return ApiResponse.success(document.to_dict())
        return ApiResponse.error("文档未找到", 404)

    @document_ns.doc('soft_delete_document')
    @document_ns.response(200, '删除成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:delete')
    def delete(self, doc_id):
        """软删除文档"""
        if DocumentService.soft_delete_document(doc_id):
            return ApiResponse.success({"msg": "文档已删除"})
        return ApiResponse.error("文档未找到", 404)

@document_ns.route('/<doc_id>/download')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentDownloadResource(Resource):
    @document_ns.doc('download_document')
    @document_ns.response(200, '下载成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:download')
    def get(self, doc_id):
        """下载文档"""
        try:
            file_path, file_name = DocumentService.download_document(doc_id)
            return send_file(
                file_path,
                as_attachment=True,
                download_name=file_name
            )
        except FileNotFoundError:
            return ApiResponse.error("文档不存在", 404)
        except Exception as e:
            return ApiResponse.error("下载失败", 500)

@document_ns.route('/<doc_id>/hard-delete')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentHardDeleteResource(Resource):
    @document_ns.doc('hard_delete_document')
    @document_ns.response(200, '删除成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:hard_delete')
    def delete(self, doc_id):
        """物理删除文档"""
        if DocumentService.hard_delete_document(doc_id):
            return ApiResponse.success({"msg": "文档已永久删除"})
        return ApiResponse.error("文档未找到", 404)

@document_ns.route('/<doc_id>/restore')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentRestoreResource(Resource):
    @document_ns.doc('restore_document')
    @document_ns.response(200, '恢复成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('document:restore')
    def post(self, doc_id):
        """恢复软删除的文档"""
        if DocumentService.restore_document(doc_id):
            return ApiResponse.success({"msg": "文档已恢复"})
        return ApiResponse.error("文档未找到或未被删除", 404) 