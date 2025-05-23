from app.api.user_api import ns as user_ns
from app.api.project_api import project_ns as project
from app.api.document_api import document_ns as document
from app.extensions import api

def register_blueprints(app):
    # 注册所有命名空间
    api.add_namespace(user_ns)
    api.add_namespace(project)
    api.add_namespace(document)
