from app.dao.document_dao import DocumentDAO
from app.utils.helpers import Helper
import os
import logging

logger = logging.getLogger(__name__)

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
    def get_documents_by_type(doc_type):
        """根据文档类型获取文档列表"""
        return DocumentDAO.get_documents_by_type(doc_type)

    @staticmethod
    def get_documents_by_project_and_type(project_id, doc_type):
        """根据项目和文档类型获取文档列表"""
        return DocumentDAO.get_documents_by_project_and_type(project_id, doc_type)

    @staticmethod
    def get_documents_by_engineering_and_type(engineering_id, doc_type):
        """根据工程和文档类型获取文档列表"""
        return DocumentDAO.get_documents_by_engineering_and_type(engineering_id, doc_type)

    @staticmethod
    def upload_document(document_data, file):
        """上传文档"""
        try:
            # 验证文件类型
            allowed_extensions = {'pdf', 'doc', 'docx', 'txt'}
            if not file or '.' not in file.filename or \
               file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
                raise ValueError(f"不支持的文件类型，仅支持 {', '.join(allowed_extensions)}")

            # 验证文件大小（最大10MB）
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            if file_size > 10 * 1024 * 1024:
                raise ValueError(f"文件大小超过限制: {file_size/1024/1024:.2f}MB，最大支持10MB")

            # 验证必填参数
            if not document_data.get('project_id'):
                raise ValueError("缺少必填参数: project_id")
            if not document_data.get('engineering_id'):
                raise ValueError("缺少必填参数: engineering_id")
            if not document_data.get('doc_type'):
                raise ValueError("缺少必填参数: doc_type")
                
            # 验证文档类型
            doc_type = int(document_data['doc_type'])
            if doc_type not in [1, 2, 3]:
                raise ValueError("文档类型参数错误，只能是1(需求)、2(大纲)或3(报告)")

            # 创建上传目录
            base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            upload_dir = os.path.join(base_dir, 'uploads', document_data['project_id'])
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir, exist_ok=True)

            logger.info(f"开始上传文档: {file.filename}, 项目ID: {document_data['project_id']}, 工程ID: {document_data['engineering_id']}, 文档类型: {document_data['doc_type']}")

            # 调用DAO层保存文档
            document = DocumentDAO.add_document(document_data, file)

            logger.info(f"文档上传成功: {document.doc_id}")
            return document

        except ValueError as e:
            logger.error(f"文档上传参数验证失败: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"文档上传失败: {str(e)}")
            raise ValueError(f"文档上传失败: {str(e)}")

    @staticmethod
    def download_document(doc_id):
        """下载文档"""
        try:
            document = DocumentDAO.get_document_by_id(doc_id)
            if not document:
                raise FileNotFoundError(f"文档不存在: {doc_id}")

            # 获取绝对路径
            base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            # 统一使用正斜杠
            relative_path = document.path.replace('\\', '/')
            file_path = os.path.join(base_dir, relative_path)
            
            logger.info(f"尝试下载文件: {file_path}")
            logger.info(f"基础目录: {base_dir}")
            logger.info(f"相对路径: {relative_path}")
            
            if not os.path.exists(file_path):
                # 检查目录是否存在
                dir_path = os.path.dirname(file_path)
                if not os.path.exists(dir_path):
                    logger.error(f"目录不存在: {dir_path}")
                    raise FileNotFoundError(f"文档目录不存在: {dir_path}")
                raise FileNotFoundError(f"文档文件不存在: {file_path}")

            return file_path, document.doc_name
        except Exception as e:
            logger.error(f"文档下载失败: {str(e)}")
            raise

    @staticmethod
    def update_document(doc_id, update_data):
        """更新文档信息"""
        try:
            return DocumentDAO.update_document(doc_id, update_data)
        except Exception as e:
            logger.error(f"更新文档失败: {str(e)}")
            raise

    @staticmethod
    def soft_delete_document(doc_id):
        """软删除文档"""
        try:
            return DocumentDAO.soft_delete_document(doc_id)
        except Exception as e:
            logger.error(f"软删除文档失败: {str(e)}")
            raise

    @staticmethod
    def restore_document(doc_id):
        """恢复软删除的文档"""
        try:
            return DocumentDAO.restore_document(doc_id)
        except Exception as e:
            logger.error(f"恢复文档失败: {str(e)}")
            raise

    @staticmethod
    def hard_delete_document(doc_id):
        """物理删除文档"""
        try:
            return DocumentDAO.hard_delete_document(doc_id) 
        except Exception as e:
            logger.error(f"物理删除文档失败: {str(e)}")
            raise 