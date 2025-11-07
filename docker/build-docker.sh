#!/bin/bash
# Docker构建和部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 项目名称
PROJECT_NAME="inventory-management"
IMAGE_NAME="inventory-system"

echo -e "${CYAN}🐳 库存管理系统 Docker 构建脚本${NC}"
echo -e "${CYAN}====================================${NC}"

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker 未安装，请先安装 Docker${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose 未安装，请先安装 Docker Compose${NC}"
    exit 1
fi

# 清理旧的镜像和容器
echo -e "${YELLOW}🧹 清理旧的容器和镜像...${NC}"
docker-compose down --remove-orphans 2>/dev/null || true
docker rmi ${IMAGE_NAME}:latest 2>/dev/null || true

# 构建Docker镜像
echo -e "${BLUE}🔨 构建 Docker 镜像...${NC}"
docker build -t ${IMAGE_NAME}:latest .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Docker 镜像构建成功${NC}"
else
    echo -e "${RED}❌ Docker 镜像构建失败${NC}"
    exit 1
fi

# 启动容器
echo -e "${BLUE}🚀 启动 Docker 容器...${NC}"
docker-compose up -d

# 等待容器启动
echo -e "${YELLOW}⏳ 等待容器启动...${NC}"
sleep 10

# 检查容器状态
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}✅ 容器启动成功${NC}"

    # 显示访问信息
    echo -e "${CYAN}====================================${NC}"
    echo -e "${GREEN}🎉 库存管理系统已成功部署！${NC}"
    echo -e "${CYAN}====================================${NC}"
    echo -e "${BLUE}📱 前端界面: ${GREEN}http://localhost:3000${NC}"
    echo -e "${BLUE}🔧 后端API:  ${GREEN}http://localhost:8000${NC}"
    echo -e "${BLUE}📖 API文档:  ${GREEN}http://localhost:8000/docs${NC}"
    echo -e "${BLUE}💚 健康检查: ${GREEN}http://localhost:8000/health${NC}"
    echo -e "${CYAN}====================================${NC}"

    # 显示容器状态
    echo -e "${YELLOW}📊 容器状态:${NC}"
    docker-compose ps

    # 显示日志
    echo -e "${YELLOW}📝 查看实时日志:${NC}"
    echo -e "   docker-compose logs -f"

else
    echo -e "${RED}❌ 容器启动失败${NC}"
    echo -e "${YELLOW}🔍 查看错误日志:${NC}"
    docker-compose logs
    exit 1
fi

echo -e "${GREEN}🎯 部署完成！${NC}"