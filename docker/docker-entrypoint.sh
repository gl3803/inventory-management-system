#!/bin/bash
set -e

# Docker入口点脚本

echo "🐳 启动库存管理系统Docker容器..."

# 设置工作目录
cd /app

# 检查是否在Docker容器中
if [ -f /.dockerenv ]; then
    echo "✅ 检测到Docker环境"

    # 设置Docker环境的特殊配置
    export DOCKER_ENV=true
    export PYTHONPATH=/app/backend

    # 初始化数据库（如果不存在）
    echo "🔧 初始化数据库..."
    cd /app/backend && python -c "
from src.models.database import init_db
init_db()
print('✅ 数据库初始化完成')
"
    cd /app

else
    echo "ℹ️ 未检测到Docker环境，使用本地配置"
fi

# 确保数据目录存在
mkdir -p /app/data

# 执行传入的命令
exec "$@"