# 使用python:3.12.12-slim作为基础镜像
FROM python:3.12.12-slim

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制后端依赖文件
COPY backend/requirements.txt ./backend/

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r backend/requirements.txt

# 复制整个项目文件
COPY . .

# 创建数据目录
RUN mkdir -p /app/data

# 确保数据库文件有正确的权限
RUN touch /app/data/inventory.db && \
    chmod 666 /app/data/inventory.db

# 暴露端口
EXPOSE 3000 8000

# 创建Docker专用的启动脚本
COPY docker/docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# 使用Docker入口点
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["python", "start-docker.py"]