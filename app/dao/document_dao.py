from app.extensions import db
from app.models.document import Document
import os
from werkzeug.utils import secure_filename
import uuid
import logging
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

class DocumentDAO:
    @staticmethod
    def get_all_documents():
        """获取所有文档"""
        try:
            return Document.query.filter_by(is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取所有文档失败: {str(e)}")
            raise

    @staticmethod
    def get_document_by_id(doc_id):
        """根据文档ID获取文档"""
        try:
            return Document.query.filter_by(doc_id=doc_id).first()
        except SQLAlchemyError as e:
            logger.error(f"获取文档失败: {str(e)}")
            raise

    @staticmethod
    def get_documents_by_project(project_id):
        """获取项目下的所有文档"""
        try:
            return Document.query.filter_by(project_id=project_id, is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取项目文档失败: {str(e)}")
            raise

    @staticmethod
    def get_documents_by_engineering(engineering_id):
        """获取工程下的所有文档"""
        try:
            return Document.query.filter_by(engineering_id=engineering_id, is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取工程文档失败: {str(e)}")
            raise

    @staticmethod
    def get_documents_by_type(doc_type):
        """根据文档类型获取文档列表"""
        try:
            return Document.query.filter_by(doc_type=doc_type, is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取文档类型列表失败: {str(e)}")
            raise

    @staticmethod
    def get_documents_by_project_and_type(project_id, doc_type):
        """根据项目和文档类型获取文档列表"""
        try:
            return Document.query.filter_by(project_id=project_id, doc_type=doc_type, is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取项目文档类型列表失败: {str(e)}")
            raise

    @staticmethod
    def get_documents_by_engineering_and_type(engineering_id, doc_type):
        """根据工程和文档类型获取文档列表"""
        try:
            return Document.query.filter_by(engineering_id=engineering_id, doc_type=doc_type, is_deleted=0).all()
        except SQLAlchemyError as e:
            logger.error(f"获取工程文档类型列表失败: {str(e)}")
            raise

    @staticmethod
    def add_document(document_data, file):
        """添加新文档"""
        try:
            # 获取原始文件名和扩展名
            original_filename = file.filename
            file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
            
            # 生成唯一的文件名（保留原始文件名，但添加UUID前缀）
            unique_filename = f"{str(uuid.uuid4())}_{original_filename}"
            
            # 生成唯一的文档ID
            doc_id = str(uuid.uuid4())
            
            # 构建文件保存路径（使用绝对路径）
            base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            upload_dir = os.path.join(base_dir, 'uploads', document_data['project_id'])
            save_path = os.path.join(upload_dir, unique_filename)
            
            # 确保目录存在
            os.makedirs(upload_dir, exist_ok=True)
            
            # 保存文件
            file.save(save_path)

            logger.info(f"文件已保存到: {save_path}")

            # 创建文档记录（保存相对路径）
            relative_path = os.path.join('uploads', document_data['project_id'], unique_filename).replace('\\', '/')
            new_document = Document(
                id=str(uuid.uuid4()),
                doc_id=doc_id,
                doc_name=original_filename,  # 保存原始文件名
                project_id=document_data['project_id'],
                engineering_id=document_data['engineering_id'],
                path=relative_path,
                document_status=0,
                doc_type=document_data['doc_type']
            )
            
            db.session.add(new_document)
            db.session.commit()
            
            logger.info(f"文档记录已创建: {doc_id}")
            return new_document
            
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"创建文档记录失败: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"保存文档文件失败: {str(e)}")
            raise

    @staticmethod
    def update_document(doc_id, update_data):
        """更新文档信息"""
        try:
            document = Document.query.filter_by(doc_id=doc_id).first()
            if document:
                for key, value in update_data.items():
                    setattr(document, key, value)
                db.session.commit()
                return document
            return None
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"更新文档失败: {str(e)}")
            raise

    @staticmethod
    def soft_delete_document(doc_id):
        """软删除文档"""
        try:
            document = Document.query.filter_by(doc_id=doc_id, is_deleted=0).first()
            if document:
                document.is_deleted = 1
                db.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"软删除文档失败: {str(e)}")
            raise

    @staticmethod
    def restore_document(doc_id):
        """恢复软删除的文档"""
        try:
            document = Document.query.filter_by(doc_id=doc_id, is_deleted=1).first()
            if document:
                document.is_deleted = 0
                db.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"恢复文档失败: {str(e)}")
            raise

    @staticmethod
    def hard_delete_document(doc_id):
        """物理删除文档"""
        try:
            document = Document.query.filter_by(doc_id=doc_id).first()
            if document:
                # 获取绝对路径
                base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                file_path = os.path.join(base_dir, document.path)
                
                # 删除文件
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"文档文件已删除: {file_path}")
                # 删除数据库记录
                db.session.delete(document)
                db.session.commit()
                return True
            return False 
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"删除文档记录失败: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"删除文档文件失败: {str(e)}")
            raise 