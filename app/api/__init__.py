from app.api.engineering_api import engineering_ns
from app.api.user_api import user_ns
from app.api.project_api import project_ns
from app.api.document_api import document_ns
from app.api.user_group import group_ns
from app.api.role_api import role_ns
from app.api.role_permission_api import role_permission_ns
from app.extensions import api
from app.api.aaa import aaa_ns
from app.api.log_api import log_ns
def register_blueprints(app):
    # 注册 API 命名空间
    api.add_namespace(engineering_ns)
    api.add_namespace(user_ns)
    api.add_namespace(project_ns)
    api.add_namespace(document_ns)
    api.add_namespace(group_ns)
    api.add_namespace(role_ns)
    api.add_namespace(role_permission_ns)
    api.add_namespace(aaa_ns)
    api.add_namespace(log_ns)
