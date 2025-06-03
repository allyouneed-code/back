from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_restx import Api
from app.errors import register_error_handlers

# 初始化所有扩展
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
api = Api(
    title='API文档',
    version='1.0',
    description='测试分析与用例设计后端API文档',
    doc='/docs',
    prefix='/api/v1'
)

def init_extensions(app):
    """初始化所有扩展"""
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)
    api.init_app(app)
    register_error_handlers(app)
