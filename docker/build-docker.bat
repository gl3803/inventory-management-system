@echo off
REM Docker构建和部署脚本 - Windows版本

setlocal enabledelayedexpansion

echo 🐳 库存管理系统 Docker 构建脚本
echo ====================================

REM 检查Docker是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker 未安装，请先安装 Docker Desktop
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose 未安装，请先安装 Docker Compose
    pause
    exit /b 1
)

REM 清理旧的镜像和容器
echo 🧹 清理旧的容器和镜像...
docker-compose down --remove-orphans 2>nul
docker rmi inventory-system:latest 2>nul

REM 构建Docker镜像
echo 🔨 构建 Docker 镜像...
docker build -t inventory-system:latest .

if errorlevel 1 (
    echo ❌ Docker 镜像构建失败
    pause
    exit /b 1
)

echo ✅ Docker 镜像构建成功

REM 启动容器
echo 🚀 启动 Docker 容器...
docker-compose up -d

REM 等待容器启动
echo ⏳ 等待容器启动...
timeout /t 10 /nobreak >nul

REM 检查容器状态
docker-compose ps | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ 容器启动失败
    echo 🔍 查看错误日志:
    docker-compose logs
    pause
    exit /b 1
)

echo ✅ 容器启动成功

REM 显示访问信息
echo ====================================
echo 🎉 库存管理系统已成功部署！
echo ====================================
echo 📱 前端界面: http://localhost:3000
echo 🔧 后端API:  http://localhost:8000
echo 📖 API文档:  http://localhost:8000/docs
echo 💚 健康检查: http://localhost:8000/health
echo ====================================

REM 显示容器状态
echo 📊 容器状态:
docker-compose ps

echo.
echo 📝 查看实时日志:
echo    docker-compose logs -f
echo.

echo 🎯 部署完成！
pause