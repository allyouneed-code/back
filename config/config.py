import os
from datetime import timedelta

class BaseConfig:
    # 基础配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default_jwt_secret')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # 测试token配置
    TEST_TOKEN = '1234567890'
    
    # CORS配置
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    CORS_METHODS = os.getenv('CORS_METHODS', 'GET,POST,PUT,DELETE,OPTIONS').split(',')
    CORS_ALLOW_HEADERS = os.getenv('CORS_ALLOW_HEADERS', 'Content-Type,Authorization').split(',')
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    
    # 安全配置
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = True
    REMEMBER_COOKIE_HTTPONLY = True
    
    # 请求限制配置
    RATELIMIT_DEFAULT = os.getenv('RATELIMIT_DEFAULT','200 per day;50 per hour')
    RATELIMIT_STORAGE_URL = os.getenv('RATELIMIT_STORAGE_URL','memory://')

class DevConfig(BaseConfig):
    DEBUG = True
    # 开发环境数据库配置
    DB_HOST = os.getenv('DEV_DB_HOST', 'localhost')
    DB_PORT = os.getenv('DEV_DB_PORT', '3306')
    DB_USER = os.getenv('DEV_DB_USER', 'root')
    DB_PWD = os.getenv('DEV_DB_PWD', '')
    DB_NAME = os.getenv('DEV_DB_NAME', 'cs')
    
    SQLALCHEMY_DATABASE_URI = f"mysql://{DB_USER}:{DB_PWD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # 开发环境特定配置
    CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000']
    LOG_LEVEL = 'DEBUG'

class TestConfig(BaseConfig):
    TESTING = True
    # 测试环境使用SQLite内存数据库
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

class ProdConfig(BaseConfig):
    DEBUG = False
    TESTING = False
    
    # 生产环境强制要求所有关键配置
    required_env_vars = [
        'DATABASE_URL',
        'SECRET_KEY',
        'JWT_SECRET_KEY',
        'CORS_ORIGINS'
    ]
    
    def __init__(self):
        # 只在生产环境下验证环境变量
        if os.getenv('FLASK_ENV') == 'production':
            for var in self.required_env_vars:
                if not os.getenv(var):
                    raise ValueError(f"Missing required environment variable: {var}")
            
            self.SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']
            self.SECRET_KEY = os.environ['SECRET_KEY']
            self.JWT_SECRET_KEY = os.environ['JWT_SECRET_KEY']
            self.CORS_ORIGINS = os.environ['CORS_ORIGINS'].split(',')
    
    # 生产环境特定配置
    LOG_LEVEL = 'WARNING'
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True

# 修改配置字典的键名
config = {
    'development': DevConfig,
    'testing': TestConfig,
    'production': ProdConfig
}
