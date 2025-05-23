from app.dao.document_dao import DocumentDAO
from app.utils.helpers import Helper
import os

class DocumentService:
    @staticmethod
    def get_all_documents():
        """获取所有文档"""
        return DocumentDAO.get_all_documents()

    @staticmethod
    def get_document_by_id(doc_id):
        """根据文档ID获取文档"""
        return DocumentDAO.get_document_by_id(doc_id)

    @staticmethod
    def get_documents_by_project(project_id):
        """获取项目下的所有文档"""
        return DocumentDAO.get_documents_by_project(project_id)

    @staticmethod
    def get_documents_by_engineering(engineering_id):
        """获取工程下的所有文档"""
        return DocumentDAO.get_documents_by_engineering(engineering_id)

    @staticmethod
    def upload_document(document_data, file):
        """上传文档"""
        # 验证文件类型
        allowed_extensions = {'pdf', 'doc', 'docx', 'txt'}
        if not file or '.' not in file.filename or \
           file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            raise ValueError("不支持的文件类型")

        # 验证文件大小（最大10MB）
        if file.content_length and file.content_length > 10 * 1024 * 1024:
            raise ValueError("文件大小超过限制")

        return DocumentDAO.add_document(document_data, file)

    @staticmethod
    def download_document(doc_id):
        """下载文档"""
        document = DocumentDAO.get_document_by_id(doc_id)
        if not document or not os.path.exists(document.path):
            raise FileNotFoundError("文档不存在")

        return document.path, document.doc_name

    @staticmethod
    def update_document(doc_id, update_data):
        """更新文档信息"""
        return DocumentDAO.update_document(doc_id, update_data)

    @staticmethod
    def soft_delete_document(doc_id):
        """软删除文档"""
        return DocumentDAO.soft_delete_document(doc_id)

    @staticmethod
    def restore_document(doc_id):
        """恢复软删除的文档"""
        return DocumentDAO.restore_document(doc_id)

    @staticmethod
    def hard_delete_document(doc_id):
        """物理删除文档"""
        return DocumentDAO.hard_delete_document(doc_id) 