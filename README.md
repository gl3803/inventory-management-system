# 库存管理系统

一个基于Web的本地库存管理系统，使用Python FastAPI后端和原生HTML/CSS/JavaScript前端。

## 功能特性

### 已实现功能
- ✅ 产品完整CRUD操作（增删改查）
- ✅ 产品搜索和高级筛选
- ✅ 库存仪表盘和统计
- ✅ 分类管理（增删查）
- ✅ 供应商管理（增删查）
- ✅ 分页和排序功能
- ✅ 库存状态监控（有库存、库存不足、缺货）
- ✅ 完全本地化，数据不上传外部平台
- ✅ 中文界面支持
- ✅ 一键启动脚本

### 计划功能
- 🚧 数据导入导出（CSV格式）
- 🚧 库存变动记录和历史
- 🚧 数据备份和恢复
- 🚧 用户权限管理

## 技术栈

- **后端**: Python 3.11+, FastAPI, SQLAlchemy, SQLite
- **前端**: HTML5, CSS3, JavaScript ES6+
- **测试**: pytest, 单元测试和集成测试

## 快速开始

### 🚀 一键启动（推荐）

使用我们的一键启动脚本，自动启动前后端服务：

**Windows用户:**
```bash
# 双击运行或在命令行中执行
start.bat
```

**macOS/Linux用户:**
```bash
python start.py
```

脚本会自动：
- ✅ 检查Python版本和依赖
- ✅ 启动后端服务 (端口8000)
- ✅ 启动前端服务 (端口3000)
- ✅ 自动打开浏览器
- ✅ 显示实时日志
- ✅ 优雅地处理停止信号

### 📋 手动启动

#### 前置要求
- Python 3.11+
- 现代浏览器 (Chrome, Firefox, Safari, Edge)

#### 安装步骤

1. 克隆项目并进入目录
```bash
git clone <repository-url>
cd kcun
```

2. 设置后端环境
```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
```

3. 启动后端服务
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

4. 启动前端服务（新开终端）
```bash
cd frontend/src
python -m http.server 3000
```

5. 访问应用
- 前端界面: http://localhost:3000
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## API使用示例

### 基础操作
```bash
# 健康检查
curl http://localhost:8000/health

# 获取产品列表
curl http://localhost:8000/api/v1/products/

# 分页获取产品
curl "http://localhost:8000/api/v1/products/?page=1&size=5"

# 按库存状态筛选
curl "http://localhost:8000/api/v1/products/?stock_status=low_stock"
```

### 管理操作
```bash
# 创建新分类
curl "http://localhost:8000/api/v1/categories/?name=办公用品&description=日常办公用品" -X POST

# 创建新供应商
curl "http://localhost:8000/api/v1/suppliers/?name=新供应商&contact_person=张三" -X POST

# 获取仪表盘统计
curl http://localhost:8000/api/v1/dashboard/stats
```

### 搜索功能
```bash
# 产品搜索
curl "http://localhost:8000/api/v1/products/?search=关键词"

# 库存状态筛选
curl "http://localhost:8000/api/v1/products/?stock_status=in_stock"   # 正常库存
curl "http://localhost:8000/api/v1/products/?stock_status=low_stock"  # 库存不足
curl "http://localhost:8000/api/v1/products/?stock_status=out_of_stock" # 缺货
```

## 项目结构

```
backend/
├── src/                    # 后端源代码
│   ├── models/            # 数据模型
│   ├── schemas/           # Pydantic模式
│   ├── api/              # API路由
│   ├── services/         # 业务逻辑
│   └── utils/            # 工具函数
└── tests/                # 测试文件

frontend/
├── src/                  # 前端源代码
│   ├── css/             # 样式文件
│   ├── js/              # JavaScript文件
│   └── assets/          # 静态资源
└── tests/               # 前端测试

data/                   # 数据库文件
docs/                   # 项目文档
specs/                  # 功能规范和设计文档
```

## 开发指南

### 代码质量

- Python代码使用Black格式化和Flake8检查
- JavaScript代码使用ESLint检查
- 所有代码必须通过测试，覆盖率≥90%

### 测试

```bash
# 后端测试
cd backend
pytest -v --cov=src

# 代码格式化
cd backend
black src/ tests/
flake8 src/ tests/
```

### 数据库

使用SQLite数据库，支持：
- 自动迁移
- 数据完整性约束
- 中文内容支持

## 部署

### 开发环境
按照快速开始步骤操作即可。

### 生产环境
- 确保定期备份数据库文件
- 配置适当的服务器设置
- 使用HTTPS（如需要）

## 贡献

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系开发团队。