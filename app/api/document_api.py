from flask import jsonify, request, send_file
from app.services.document_services import DocumentService
from app.utils.response import ApiResponse
from app.extensions import api, db
from flask_restx import Resource, Namespace
from app.middleware.auth import login_required, require_permission
import os
from app.models.document import Document
import logging

# 创建命名空间
document_ns = Namespace('documents', description='文档管理接口')

logger = logging.getLogger(__name__)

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
    @require_permission('PERM_DOC_UPLOAD')
    def post(self):
        """上传文档"""
        try:
            if 'file' not in request.files:
                return ApiResponse.error("未找到文件", 400)
                
            file = request.files['file']
            if file.filename == '':
                return ApiResponse.error("未选择文件", 400)
                
            # 验证文件类型
            allowed_extensions = {'pdf', 'doc', 'docx', 'txt'}
            file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            if file_ext not in allowed_extensions:
                return ApiResponse.error(f"不支持的文件类型: {file_ext}，仅支持 {', '.join(allowed_extensions)}", 400)
            
            # 验证文件大小
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            if file_size > 10 * 1024 * 1024:  # 10MB
                return ApiResponse.error(f"文件大小超过限制: {file_size/1024/1024:.2f}MB，最大支持10MB", 400)
            
            # 验证必填参数
            project_id = request.form.get('project_id')
            engineering_id = request.form.get('engineering_id')
            if not project_id or not engineering_id:
                return ApiResponse.error("缺少必填参数: project_id 或 engineering_id", 400)
            
            document_data = {
                'project_id': project_id,
                'engineering_id': engineering_id
            }
            
            document = DocumentService.upload_document(document_data, file)
            return ApiResponse.success(document.to_dict())
            
        except ValueError as e:
            return ApiResponse.error(str(e), 400)
        except Exception as e:
            return ApiResponse.error(f"上传失败: {str(e)}", 500)

@document_ns.route('/<doc_id>')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentResource(Resource):
    @document_ns.doc('get_document')
    @document_ns.response(200, '成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('PERM_DOC_VIEW')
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
    @require_permission('PERM_DOC_VIEW')
    def put(self, doc_id):
        """更新文档信息"""
        data = request.get_json()
        document = DocumentService.update_document(doc_id, data)
        if document:
            return ApiResponse.success(document.to_dict())
        return ApiResponse.error("文档未找到", 404)

@document_ns.route('/delete')
class DocumentDeleteResource(Resource):
    @document_ns.doc('delete_document')
    @document_ns.response(200, '删除成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('PERM_DOC_DELETE')
    def post(self):
        """软删除文档"""
        try:
            # 从form-data获取文档ID
            doc_id = request.form.get('doc_id')
            if not doc_id:
                return ApiResponse.error("缺少必要参数: doc_id", 400)

            if DocumentService.soft_delete_document(doc_id):
                return ApiResponse.success({"msg": "文档已删除"})
            return ApiResponse.error("文档未找到", 404)
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            return ApiResponse.error(f"删除失败: {str(e)}", 500)

@document_ns.route('/download')
@document_ns.doc(params={'doc_id': '文档ID'})
class DocumentDownloadResource(Resource):
    @document_ns.doc('download_document')
    @document_ns.response(200, '下载成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('PERM_DOC_DOWNLOAD')
    def post(self):
        """下载文档"""
        try:
            # 从form-data获取文档ID
            doc_id = request.form.get('doc_id')
            if not doc_id:
                return ApiResponse.error("缺少必要参数: doc_id", 400)
            
            logger.info(f"开始下载文档: {doc_id}")
            file_path, file_name = DocumentService.download_document(doc_id)
            
            if not os.path.exists(file_path):
                logger.error(f"文档文件不存在: {file_path}")
                return ApiResponse.error("文档文件不存在", 404)
                
            logger.info(f"文档下载成功: {file_path}")
            return send_file(
                file_path,
                as_attachment=True,
                download_name=file_name,
                mimetype='application/octet-stream'
            )
        except FileNotFoundError as e:
            logger.error(f"文档不存在: {str(e)}")
            return ApiResponse.error(str(e), 404)
        except Exception as e:
            logger.error(f"文档下载失败: {str(e)}")
            return ApiResponse.error(f"下载失败: {str(e)}", 500)

@document_ns.route('/hard-delete')
class DocumentHardDeleteResource(Resource):
    @document_ns.doc('hard_delete_document')
    @document_ns.response(200, '删除成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('PERM_DOC_DELETE')
    def post(self):
        """物理删除文档"""
        try:
            # 从form-data获取文档ID
            doc_id = request.form.get('doc_id')
            if not doc_id:
                return ApiResponse.error("缺少必要参数: doc_id", 400)

            if DocumentService.hard_delete_document(doc_id):
                return ApiResponse.success({"msg": "文档已永久删除"})
            return ApiResponse.error("文档未找到", 404)
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            return ApiResponse.error(f"删除失败: {str(e)}", 500)

@document_ns.route('/restore')
class DocumentRestoreResource(Resource):
    @document_ns.doc('restore_document')
    @document_ns.response(200, '恢复成功')
    @document_ns.response(404, '文档未找到')
    @document_ns.response(401, '未登录')
    @document_ns.response(403, '无权限')
    @login_required
    @require_permission('PERM_DOC_RESTORE')
    def post(self):
        """恢复软删除的文档"""
        try:
            # 从form-data获取文档ID
            doc_id = request.form.get('doc_id')
            if not doc_id:
                return ApiResponse.error("缺少必要参数: doc_id", 400)

            if DocumentService.restore_document(doc_id):
                return ApiResponse.success({"msg": "文档已恢复"})
            return ApiResponse.error("文档未找到或未被删除", 404)
        except Exception as e:
            logger.error(f"恢复文档失败: {str(e)}")
            return ApiResponse.error(f"恢复失败: {str(e)}", 500) 