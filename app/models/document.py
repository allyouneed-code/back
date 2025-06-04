from app.extensions import db

class Document(db.Model):
    __tablename__ = 'document_main'
    id = db.Column(db.String(255), primary_key=True, comment='唯一id')
    doc_id = db.Column(db.String(64), unique=True, nullable=False, comment='文档ID')
    doc_name = db.Column(db.String(100), nullable=False, comment='文档名称')
    project_id = db.Column(db.String(64), nullable=False, comment='所属项目')
    engineering_id = db.Column(db.String(64), nullable=False, comment='所属工程')
    create_time = db.Column(db.DateTime, nullable=False, server_default=db.func.current_timestamp(), comment='创建时间')
    path = db.Column(db.String(255), nullable=False, comment='文档路径')
    document_status = db.Column(db.SmallInteger, nullable=False, default=0, comment='0代表未解析，1代表已解析')
    doc_type = db.Column(db.SmallInteger, nullable=False, default=1, comment='文档类型(1:需求，2:大纲，3:报告)')
    is_deleted = db.Column(db.SmallInteger, nullable=False, default=0, comment='0代表未删除，1代表已删除')

    def to_dict(self):
        return {
            'id': self.id,
            'docId': self.doc_id,
            'docName': self.doc_name,
            'projectId': self.project_id,
            'engineeringId': self.engineering_id,
            'createTime': self.create_time.isoformat() if self.create_time else None,
            'path': self.path,
            'documentStatus': self.document_status,
            'docType': self.doc_type,
            'isDeleted': self.is_deleted
        } 