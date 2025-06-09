from flask import Flask
from app.extensions import init_extensions
from config import config
from app.api import register_blueprints
from app.middleware.auth import init_permissions

def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # 初始化所有扩展
    init_extensions(app)
    
    # 注册蓝图
    register_blueprints(app)
    
    # 初始化权限
    init_permissions(app)

    return app
