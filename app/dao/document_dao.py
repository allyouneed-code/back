from app.models.document import Document
from app.extensions import db
from sqlalchemy.exc import SQLAlchemyError
import logging
import uuid
import os
from datetime import datetime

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
    def get_documents_by_deleted_status(is_deleted):
        """根据软删除状态获取文档列表"""
        try:
            return Document.query.filter_by(is_deleted=is_deleted).all()
        except SQLAlchemyError as e:
            logger.error(f"获取软删除状态文档列表失败: {str(e)}")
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
        """添加文档"""
        try:
            logger.info(f"开始添加文档到数据库，数据: {document_data}")
            
            # 生成文档ID
            doc_id = str(uuid.uuid4())
            logger.info(f"生成文档ID: {doc_id}")
            
            # 确保上传目录存在
            base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            project_dir = os.path.join(base_dir, 'uploads', document_data['project_id'])
            logger.info(f"项目目录: {project_dir}")
            if not os.path.exists(project_dir):
                os.makedirs(project_dir, exist_ok=True)
                logger.info(f"创建项目目录: {project_dir}")

            # 获取原始文件名和扩展名
            original_filename = file.filename
            file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
            logger.info(f"原始文件名: {original_filename}, 扩展名: {file_ext}")

            # 生成时间戳文件夹名
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            timestamp_dir = os.path.join(project_dir, timestamp)
            logger.info(f"创建时间戳目录: {timestamp_dir}")
            os.makedirs(timestamp_dir, exist_ok=True)

            # 保存文件到时间戳目录
            file_path = os.path.join(timestamp_dir, original_filename)
            logger.info(f"保存文件到: {file_path}")
            
            # 确保文件指针在开始位置
            file.seek(0)
            
            # 保存文件
            file.save(file_path)
            
            # 验证文件是否成功保存
            if not os.path.exists(file_path):
                logger.error(f"文件保存失败: {file_path}")
                raise IOError("文件保存失败")
            
            # 验证文件大小
            original_size = file.tell()
            saved_size = os.path.getsize(file_path)
            logger.info(f"原始文件大小: {original_size/1024/1024:.2f}MB")
            logger.info(f"保存后文件大小: {saved_size/1024/1024:.2f}MB")
            
            if original_size != saved_size:
                logger.error(f"文件大小不匹配: 原始={original_size}, 保存后={saved_size}")
                raise IOError("文件保存后大小与原始大小不匹配")

            # 创建文档记录
            document = Document(
                id=str(uuid.uuid4()),  # 生成唯一ID
                doc_id=doc_id,
                project_id=document_data['project_id'],
                engineering_id=document_data['engineering_id'],
                doc_type=document_data['doc_type'],
                doc_name=original_filename,  # 使用原始文件名
                path=os.path.join('uploads', document_data['project_id'], timestamp, original_filename).replace('\\', '/'),  # 统一使用正斜杠
                create_time=datetime.now(),
                is_deleted=0
            )
            logger.info(f"创建文档记录: {document.to_dict()}")

            db.session.add(document)
            db.session.commit()
            logger.info(f"文档记录保存成功: {doc_id}")

            return document
        except Exception as e:
            db.session.rollback()
            logger.error(f"添加文档失败: {str(e)}")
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