# 使用 Python 官方镜像作为基础镜像
FROM python:3.13

# 设置工作目录
WORKDIR /app

RUN apt-get update && apt-get install -y \
    pkg-config \
    libmariadb-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 设置 Flask 运行环境
ENV FLASK_ENV=production
ENV FLASK_APP=run.py

RUN pip install gunicorn

# 生产环境使用 Gunicorn，支持环境变量配置
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "--keep-alive", "2", "--max-requests", "1000", "--max-requests-jitter", "100", "app:create_app()"]
