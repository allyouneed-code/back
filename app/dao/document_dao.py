from app.extensions import db
from app.models.document import Document
import os
from werkzeug.utils import secure_filename
import uuid

class DocumentDAO:
    @staticmethod
    def get_all_documents():
        """获取所有文档"""
        return Document.query.filter_by(is_deleted=0).all()

    @staticmethod
    def get_document_by_id(doc_id):
        """根据文档ID获取文档"""
        return Document.query.filter_by(doc_id=doc_id).first()

    @staticmethod
    def get_documents_by_project(project_id):
        """获取项目下的所有文档"""
        return Document.query.filter_by(project_id=project_id, is_deleted=0).all()

    @staticmethod
    def get_documents_by_engineering(engineering_id):
        """获取工程下的所有文档"""
        return Document.query.filter_by(engineering_id=engineering_id, is_deleted=0).all()

    @staticmethod
    def add_document(document_data, file):
        """添加新文档"""
        # 生成安全的文件名
        filename = secure_filename(file.filename)
        # 生成唯一的文档ID
        doc_id = str(uuid.uuid4())
        # 构建文件保存路径
        save_path = os.path.join('uploads', doc_id, filename)
        # 确保目录存在
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        # 保存文件
        file.save(save_path)

        # 创建文档记录
        new_document = Document(
            doc_id=doc_id,
            doc_name=filename,
            project_id=document_data['project_id'],
            engineering_id=document_data['engineering_id'],
            path=save_path,
            document_status=0
        )
        db.session.add(new_document)
        db.session.commit()
        return new_document

    @staticmethod
    def update_document(doc_id, update_data):
        """更新文档信息"""
        document = Document.query.filter_by(doc_id=doc_id).first()
        if document:
            for key, value in update_data.items():
                setattr(document, key, value)
            db.session.commit()
            return document
        return None

    @staticmethod
    def soft_delete_document(doc_id):
        """软删除文档"""
        document = Document.query.filter_by(doc_id=doc_id, is_deleted=0).first()
        if document:
            document.is_deleted = 1
            db.session.commit()
            return True
        return False

    @staticmethod
    def restore_document(doc_id):
        """恢复软删除的文档"""
        document = Document.query.filter_by(doc_id=doc_id, is_deleted=1).first()
        if document:
            document.is_deleted = 0
            db.session.commit()
            return True
        return False

    @staticmethod
    def hard_delete_document(doc_id):
        """物理删除文档"""
        document = Document.query.filter_by(doc_id=doc_id).first()
        if document:
            # 删除文件
            if os.path.exists(document.path):
                os.remove(document.path)
            # 删除数据库记录
            db.session.delete(document)
            db.session.commit()
            return True
        return False 