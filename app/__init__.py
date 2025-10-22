from flask import Flask
from app.extensions import init_extensions
from app.api import register_blueprints
from app.middleware.auth import init_permissions
from config.config import get_config
import logging
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(get_config())

    # 配置 logging
    handler = logging.StreamHandler()  # 输出到 stderr
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s"
    )
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    app.logger.info("Flask app 创建成功")

    app.logger.info(f"当前环境: {os.getenv('FLASK_ENV')}")

    # 初始化所有扩展
    init_extensions(app)
    
    # 注册蓝图
    register_blueprints(app)
    
    # 初始化权限
    init_permissions(app)

    return app
