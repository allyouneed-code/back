import os
from dotenv import load_dotenv

# 根据 FLASK_ENV 自动加载对应环境文件
env = os.getenv("FLASK_ENV", "development")
dotenv_path = {
    "development": ".env.development",
    "test": ".env.test",
    "prod": ".env.prod"
}.get(env, ".env.development")

# 先加载基础配置
load_dotenv(".env.base")
# 再覆盖环境配置
load_dotenv(dotenv_path, override=True)


class BaseConfig:
    # 基础配置（来自 .env.base）
    SECRET_KEY = os.getenv("SECRET_KEY", "default_secret")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default_jwt_secret")

    # JWT 配置
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))
    JWT_REFRESH_TOKEN_EXPIRES = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 2592000))

    # 数据库
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///default.db")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CORS
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    CORS_METHODS = os.getenv("CORS_METHODS", "GET,POST,PUT,DELETE,OPTIONS").split(",")
    CORS_ALLOW_HEADERS = os.getenv("CORS_ALLOW_HEADERS", "Content-Type,Authorization").split(",")

    # 日志
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = os.getenv(
        "LOG_FORMAT",
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # 安全配置
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "True").lower() == "true"
    SESSION_COOKIE_HTTPONLY = os.getenv("SESSION_COOKIE_HTTPONLY", "True").lower() == "true"
    REMEMBER_COOKIE_SECURE = os.getenv("REMEMBER_COOKIE_SECURE", "True").lower() == "true"
    REMEMBER_COOKIE_HTTPONLY = os.getenv("REMEMBER_COOKIE_HTTPONLY", "True").lower() == "true"

    # 请求限制
    RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "200 per day;50 per hour")
    RATELIMIT_STORAGE_URL = os.getenv("RATELIMIT_STORAGE_URL", "memory://")


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    TESTING = False


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False


class ProductionConfig(BaseConfig):
    DEBUG = False
    TESTING = False
    # 生产环境常用配置
    HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT = int(os.getenv("FLASK_PORT", 5000))


def get_config():
    """根据环境变量返回对应配置类"""
    if env == "development":
        return DevelopmentConfig
    elif env == "test":
        return TestingConfig
    elif env == "prod":
        return ProductionConfig
    return BaseConfig
