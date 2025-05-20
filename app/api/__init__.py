from app.api.user_api import ns as user_ns
from app.extensions import api

def register_blueprints(app):
    # 注册所有命名空间
    api.add_namespace(user_ns)
