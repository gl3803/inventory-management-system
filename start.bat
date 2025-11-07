@echo off
chcp 65001 >nul
title 库存管理系统

echo.
echo ========================================
echo 📦  库存管理系统 - 一键启动脚本
echo ========================================
echo ✨ 正在启动库存管理系统...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未找到Python，请先安装Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python已安装
echo.

REM 启动Python脚本
echo 🚀 正在启动一键启动脚本...
python start.py

pause