import os
from dotenv import load_dotenv
from app import create_app

# 首先加载基础配置
load_dotenv('.env')

# 根据环境变量加载对应的环境配置
env = os.getenv('FLASK_ENV', 'development')  # 默认使用development环境
load_dotenv(f'.env.{env}', override=True)

# 创建应用实例，传入环境名称
app = create_app(config_name=env)

if __name__ == '__main__':
    # 启动应用
    app.run(
        host=os.getenv('FLASK_HOST', '0.0.0.0'),
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=app.config['DEBUG']
    )


