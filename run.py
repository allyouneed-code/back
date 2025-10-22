import os
from app import create_app
from config.config import get_config
# ============================
# 1️⃣ 获取环境配置类
# ============================
app_config = get_config()

# ============================
# 2️⃣ 创建 Flask 应用
# ============================
app = create_app()

# ============================
# 3️⃣ 调试信息输出（可选）
# ============================
print(f"\n==== 当前环境: {os.getenv('FLASK_ENV', 'development')} ====")
print(f"DEBUG: {app.config.get('DEBUG')}")
print(f"TESTING: {app.config.get('TESTING')}")
print(f"SQLALCHEMY_DATABASE_URI: {app.config.get('SQLALCHEMY_DATABASE_URI')}")
print(f"CORS_ORIGINS: {app.config.get('CORS_ORIGINS')}")
print(f"LOG_LEVEL: {app.config.get('LOG_LEVEL')}")
print("===========================\n")

# ============================
# 4️⃣ 启动 Flask
# ============================
if __name__ == "__main__":
    host = getattr(app_config, "HOST", "0.0.0.0")
    port = getattr(app_config, "PORT", 5000)
    debug = app.config.get("DEBUG", False)

    app.run(host=host, port=port, debug=debug)
