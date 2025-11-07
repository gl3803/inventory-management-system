# 库存管理系统开发指南

自动生成自所有功能计划。最后更新: 2025-11-06

## 活跃技术

### 后端
- **Python**: 3.11+
- **FastAPI**: 0.104.1 - RESTful API框架
- **SQLAlchemy**: 2.0.23 - ORM框架
- **Pydantic**: 2.5.0 - 数据验证和序列化
- **SQLite**: 本地数据库
- **Uvicorn**: ASGI服务器
- **Pytest**: 测试框架

### 前端
- **HTML5**: 标记语言
- **CSS3**: 样式表
- **JavaScript ES6+**: 编程语言（原生，无框架）
- **Fetch API**: HTTP请求

### 开发工具
- **Black**: Python代码格式化
- **Flake8**: Python静态分析
- **Mypy**: Python类型检查
- **ESLint**: JavaScript代码检查

## 项目结构

```text
backend/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── models/              # 数据库模型
│   │   ├── database.py      # 数据库连接
│   │   ├── product.py       # 产品模型
│   │   ├── category.py      # 分类模型
│   │   └── supplier.py      # 供应商模型
│   ├── schemas/             # Pydantic模式
│   │   ├── product.py       # 产品模式
│   │   ├── category.py      # 分类模式
│   │   └── supplier.py      # 供应商模式
│   ├── api/                 # API路由
│   │   ├── deps.py          # 依赖项
│   │   └── v1/              # API版本1
│   │       ├── products.py  # 产品端点
│   │       ├── categories.py # 分类端点
│   │       └── suppliers.py # 供应商端点
│   ├── services/            # 业务逻辑
│   │   ├── product_service.py
│   │   ├── search_service.py
│   │   └── dashboard_service.py
│   └── utils/               # 工具函数
│       └── helpers.py
├── tests/                   # 测试文件
│   ├── unit/                # 单元测试
│   └── integration/         # 集成测试
├── requirements.txt         # Python依赖
└── pyproject.toml          # 项目配置

frontend/
├── src/
│   ├── index.html           # 主页面
│   ├── css/                 # 样式文件
│   │   ├── main.css         # 主样式
│   │   ├── components.css   # 组件样式
│   │   └── dashboard.css    # 仪表盘样式
│   ├── js/                  # JavaScript文件
│   │   ├── main.js          # 主脚本
│   │   ├── api.js           # API调用
│   │   ├── components/      # 组件脚本
│   │   └── utils/           # 工具脚本
│   └── assets/              # 静态资源
└── tests/                   # 前端测试

data/
└── inventory.db            # SQLite数据库文件

specs/001-inventory-management/
├── plan.md                 # 实施计划
├── research.md             # 技术研究
├── data-model.md           # 数据模型
├── quickstart.md           # 快速开始
└── contracts/              # API合同
    └── api.yaml            # OpenAPI规范
```

## 命令

### 开发命令
```bash
# 启动后端开发服务器
cd backend && uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# 启动前端开发服务器
cd frontend/src && python -m http.server 3000

# 运行后端测试
cd backend && pytest tests/ -v --cov=src

# 代码格式化
cd backend && black src/ tests/
cd backend && flake8 src/ tests/
cd backend && mypy src/

# 数据库初始化
cd backend && python -c "from src.models.database import init_db; init_db()"
```

### API测试
```bash
# 健康检查
curl http://localhost:8000/health

# 获取产品列表
curl http://localhost:8000/api/v1/products

# 创建产品
curl -X POST "http://localhost:8000/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{"product_code":"P001","name":"测试产品","purchase_price":100.0,"suggested_retail_price":150.0}'
```

## 代码风格

### Python
- 遵循 PEP 8 标准
- 使用 Black 进行代码格式化
- 使用类型提示 (Type Hints)
- 函数和类必须有中文文档字符串
- 变量和函数名使用英文，注释使用中文

### JavaScript
- 使用 ES6+ 语法
- 使用 ESLint 进行代码检查
- 函数和变量使用驼峰命名法
- 注释使用中文

### 通用规则
- 所有面向用户的文本使用中文
- 错误消息使用中文
- API文档使用中文描述
- 测试用例描述使用中文

## 项目原则

### 宪法要求
- **代码覆盖率**: 必须≥90%
- **API响应时间**: 必须≤2秒
- **数据库查询时间**: 必须≤100ms
- **错误率**: 必须≤0.1%
- 所有代码必须通过代码审查
- 测试驱动开发 (TDD)

### 本地化要求
- 数据不上传至任何外部平台
- 完全本地运行
- SQLite数据库存储
- 支持离线使用

## 最近变更

### 2025-11-06
- 完成库存管理系统功能规划
- 确定技术栈：Python FastAPI + 原生JavaScript
- 完成数据库设计和API规范
- 创建快速开始指南

## 核心功能

1. **产品管理**: 增删改查产品信息
2. **搜索筛选**: 按名称、编号、分类筛选产品
3. **库存跟踪**: 实时库存监控和低库存警报
4. **仪表盘**: 统计信息和可视化数据
5. **数据导入导出**: CSV格式批量数据处理

## API端点

- `/api/v1/products` - 产品管理
- `/api/v1/categories` - 分类管理
- `/api/v1/suppliers` - 供应商管理
- `/api/v1/dashboard/stats` - 仪表盘数据
- `/api/v1/products/search` - 产品搜索

<!-- MANUAL ADDITIONS START -->
<!-- 以下内容为手动添加，不会被自动覆盖 -->

### 开发注意事项
- 确保所有功能都有对应的测试用例
- API响应时间必须满足宪法要求
- 前端界面响应时间≤200ms
- 支持现代浏览器的无障碍访问
- 所有用户界面文本使用中文

### 数据库注意事项
- 使用UTF-8编码支持中文
- 创建适当的索引优化查询性能
- 实施定期备份策略
- 维护数据完整性约束

<!-- MANUAL ADDITIONS END -->
