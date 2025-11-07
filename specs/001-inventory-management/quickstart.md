# 快速开始指南：库存管理系统

**功能分支**: `001-inventory-management`
**创建时间**: 2025-11-06
**系统版本**: v1.0.0
**技术栈**: Python 3.12+ + FastAPI + SQLite

## 系统概述

库存管理系统是一个基于Web的本地应用程序，采用前后端分离架构：

### 核心特性
- **后端**: Python 3.12+ + FastAPI + SQLite数据库
- **前端**: 原生HTML5/CSS3/JavaScript ES6+
- **数据存储**: 完全本地化，不上传至任何外部平台
- **中文支持**: 完整的中文界面和文档支持
- **高性能**: 支持 50,000+ 产品记录，查询响应 <100ms

### 主要功能
- 产品库存管理（增删改查）
- 高级搜索和多维度筛选
- 分类和供应商管理
- 库存状态监控和警报
- 仪表盘统计和可视化
- 数据导入导出（CSV格式）
- 库存变动记录和审计追踪

## 环境要求

### 系统要求
- **操作系统**: Windows 10+, macOS 10.14+, Linux (Ubuntu 18.04+)
- **Python版本**: Python 3.12+ （推荐使用最新版本）
- **浏览器**: Chrome 90+, Firefox 88+, Edge 90+, Safari 14+

### 硬件要求
- **内存**: 最小4GB，推荐8GB
- **存储空间**: 最小500MB可用空间
- **处理器**: 双核2.0GHz或更高

## 安装指南

### 步骤1: 环境准备

#### 检查Python版本
```bash
python --version
# 或
python3 --version
```

如果版本低于3.11，请从 [Python官网](https://www.python.org/downloads/) 下载安装。

#### 克隆项目（如果使用Git）
```bash
git clone <repository-url>
cd inventory-management
```

### 步骤2: 后端环境配置

#### 创建虚拟环境
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

#### requirements.txt 内容
```
# Web框架
fastapi==0.104.1
uvicorn[standard]==0.24.0

# 数据库和ORM
sqlalchemy==2.0.23
alembic==1.13.0

# 数据验证和序列化
pydantic==2.5.0
pydantic-settings==2.1.0

# 文件处理
python-multipart==0.0.6

# 测试框架
pytest==7.4.3
pytest-cov==4.1.0
pytest-asyncio==0.21.1
httpx==0.25.2

# 开发工具
black==23.11.0
flake8==6.1.0
mypy==1.7.1
pre-commit==3.6.0

# 可选：性能监控
# python-json-logger==2.0.7
```

### 步骤3: 数据库初始化

#### 创建数据库
```bash
# 在backend目录下执行
python -c "
from src.models.database import init_db
init_db()
print('数据库初始化完成')
"
```

#### 运行数据库迁移（如果需要）
```bash
alembic upgrade head
```

### 步骤4: 启动后端服务

```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

服务启动成功后，会显示：
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 步骤5: 前端配置

#### 启动本地服务器（推荐）
```bash
cd frontend
# 使用Python内置服务器
python -m http.server 3000

# 或使用Node.js（如果已安装）
npx http-server -p 3000
```

#### 直接打开文件（简单方式）
直接在浏览器中打开 `frontend/src/index.html`

## 验证安装

### 访问应用
- **前端界面**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

### 验证API连接
在浏览器中访问 http://localhost:8000/api/v1/products，应该返回空的产品列表。

## 基础功能使用

### 1. 添加第一个产品

#### 通过API
```bash
curl -X POST "http://localhost:8000/api/v1/products" \
     -H "Content-Type: application/json" \
     -d '{
       "product_code": "P001",
       "name": "测试产品",
       "purchase_price": 100.00,
       "suggested_retail_price": 150.00,
       "current_stock": 50
     }'
```

#### 通过Web界面
1. 访问 http://localhost:3000
2. 点击"添加产品"按钮
3. 填写产品信息
4. 点击"保存"

### 2. 搜索产品
- 在搜索框中输入产品名称或编号
- 使用筛选器按分类或供应商筛选
- 查看库存状态（有库存/库存不足/缺货）

### 3. 查看仪表盘
- 访问"仪表盘"页面
- 查看产品总数、库存状态、库存总价值等统计信息

## 开发环境设置

### 代码质量工具

#### 安装开发依赖
```bash
pip install black flake8 mypy pre-commit
```

#### 配置pre-commit
```bash
pre-commit install
```

#### 代码格式化
```bash
# Python代码格式化
black backend/src/
flake8 backend/src/
mypy backend/src/

# JavaScript代码检查（如果配置了ESLint）
cd frontend
npm run lint
```

### 测试

#### 运行后端测试
```bash
cd backend
pytest tests/ -v --cov=src
```

#### 前端测试
```bash
cd frontend
# 手动测试主要功能
# 或配置自动化测试框架
```

## 常见问题解决

### 端口冲突
如果8000或3000端口被占用，可以使用其他端口：
```bash
# 后端使用8001端口
uvicorn src.main:app --port 8001

# 前端使用3001端口
python -m http.server 3001
```

### 数据库问题
如果数据库出现问题，可以重新初始化：
```bash
# 删除现有数据库文件
rm data/inventory.db

# 重新初始化
python -c "
from src.models.database import init_db
init_db()
"
```

### Python依赖问题
如果遇到依赖冲突，建议使用新的虚拟环境：
```bash
# 删除现有虚拟环境
rm -rf venv

# 重新创建
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 浏览器缓存问题
如果前端页面没有更新：
1. 按 Ctrl+F5 强制刷新
2. 或打开开发者工具，右键刷新按钮选择"清空缓存并硬性重新加载"

## 性能优化建议

### 数据库优化
- 定期清理过期的库存变动记录
- 为大数据集创建适当的索引
- 考虑定期数据库维护

### 前端优化
- 启用浏览器缓存
- 压缩静态资源
- 使用CDN（如果部署到远程）

## 数据备份

### 自动备份脚本
创建 `scripts/backup.py`:
```python
import shutil
import datetime
import os

def backup_database():
    source = "data/inventory.db"
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = "backups"

    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    backup_file = f"{backup_dir}/inventory_{timestamp}.db"
    shutil.copy2(source, backup_file)
    print(f"数据库已备份至: {backup_file}")

if __name__ == "__main__":
    backup_database()
```

### 定期备份
设置定时任务（Windows任务计划程序或Linux cron）定期执行备份脚本。

## 安全注意事项

### 本地安全
- 确保只有授权用户可以访问数据库文件
- 定期更新Python依赖包
- 使用强密码保护系统

### 数据保护
- 定期备份数据库
- 测试备份恢复流程
- 考虑实施文件权限控制

## 获取帮助

### 文档资源
- **API文档**: http://localhost:8000/docs
- **用户手册**: `docs/USER_GUIDE.md`
- **开发文档**: `docs/DEVELOPMENT.md`

### 故障排除
1. 检查控制台错误信息
2. 验证网络连接
3. 确认服务状态
4. 查看日志文件

### 联系支持
如果遇到无法解决的问题，请：
1. 收集错误信息和日志
2. 记录操作步骤
3. 联系开发团队

## 下一步

安装完成后，建议：
1. 阅读完整的用户手册
2. 了解API详细文档
3. 配置定期备份
4. 根据业务需求自定义系统设置

---

**注意**: 本系统设计为本地使用，所有数据存储在本地。请确保定期备份重要数据，并采取适当的安全措施保护数据库文件。