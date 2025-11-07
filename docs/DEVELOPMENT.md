# 库存管理系统开发文档

## 项目架构

### 技术栈
- **后端**: Python 3.12+ + FastAPI + SQLite
- **前端**: HTML5 + CSS3 + JavaScript ES6+
- **数据库**: SQLite 3.x
- **测试**: pytest (后端), 手动测试 (前端)

### 目录结构

```
backend/
├── src/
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
├── tests/                   # 测试文件
├── requirements.txt         # Python依赖
└── pyproject.toml          # 项目配置

frontend/
├── src/
│   ├── index.html           # 主页面
│   ├── css/                 # 样式文件
│   ├── js/                  # JavaScript文件
│   │   ├── main.js          # 主脚本
│   │   ├── api.js           # API调用
│   │   ├── components/      # 组件脚本
│   │   └── utils/           # 工具脚本
│   └── assets/              # 静态资源
└── package.json             # 前端依赖

data/
└── inventory.db            # SQLite数据库文件
```

## 开发环境设置

### 后端开发

1. **安装Python依赖**
```bash
cd backend
pip install -r requirements.txt
```

2. **运行开发服务器**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

3. **运行测试**
```bash
pytest tests/ -v --cov=src
```

4. **代码格式化**
```bash
black src/ tests/
flake8 src/ tests/
mypy src/
```

### 前端开发

1. **安装Node.js依赖**
```bash
cd frontend
npm install
```

2. **运行开发服务器**
```bash
npm run dev
# 或
python -m http.server 3000 --directory src
```

3. **代码检查**
```bash
npm run lint
npm run lint:fix
```

## API设计

### 基础URL
```
http://localhost:8000/api/v1
```

### 端点列表

#### 产品管理
- `GET /products` - 获取产品列表
- `POST /products` - 创建新产品
- `GET /products/{id}` - 获取产品详情
- `PUT /products/{id}` - 更新产品信息
- `DELETE /products/{id}` - 删除产品
- `GET /products/search` - 搜索产品

#### 分类管理
- `GET /categories` - 获取分类列表
- `POST /categories` - 创建新分类
- `PUT /categories/{id}` - 更新分类
- `DELETE /categories/{id}` - 删除分类

#### 供应商管理
- `GET /suppliers` - 获取供应商列表
- `POST /suppliers` - 创建新供应商
- `PUT /suppliers/{id}` - 更新供应商
- `DELETE /suppliers/{id}` - 删除供应商

#### 仪表盘
- `GET /dashboard/stats` - 获取统计数据

### API文档
启动后端服务后，访问 http://localhost:8000/docs 查看完整API文档。

## 数据库设计

### 主要表结构

#### products (产品表)
- `id` - 主键
- `product_code` - 产品编号（唯一）
- `name` - 产品名称
- `description` - 产品描述
- `category_id` - 分类ID（外键）
- `supplier_id` - 供应商ID（外键）
- `purchase_price` - 进货价
- `suggested_retail_price` - 建议售价
- `current_stock` - 当前库存
- `minimum_stock` - 最低库存
- `location` - 存储位置
- `notes` - 备注
- `created_at` - 创建时间
- `updated_at` - 更新时间

#### categories (分类表)
- `id` - 主键
- `name` - 分类名称
- `description` - 分类描述
- `parent_id` - 父分类ID
- `created_at` - 创建时间
- `updated_at` - 更新时间

#### suppliers (供应商表)
- `id` - 主键
- `name` - 供应商名称
- `contact_person` - 联系人
- `phone` - 电话
- `email` - 邮箱
- `address` - 地址
- `created_at` - 创建时间
- `updated_at` - 更新时间

## 开发规范

### Python代码规范
- 遵循PEP 8标准
- 使用类型提示
- 编写中文文档字符串
- 函数名使用英文，注释使用中文

### JavaScript代码规范
- 使用ES6+语法
- 使用驼峰命名法
- 注释使用中文
- 避免全局变量

### 测试要求
- 后端测试覆盖率≥90%
- 所有API端点都需要测试
- 前端功能需要手动测试

## 部署

### 本地部署

1. **构建前端**
```bash
cd frontend/src
# 压缩CSS和JS文件（可选）
```

2. **启动后端**
```bash
cd backend
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

3. **配置反向代理**（可选）
使用Nginx或Apache配置反向代理。

### 生产部署

1. **设置环境变量**
```bash
export DATABASE_URL="sqlite:///./data/inventory.db"
export SECRET_KEY="your-secret-key"
```

2. **使用WSGI服务器**
```bash
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查数据库文件权限
   - 确认SQLite版本兼容性

2. **API响应慢**
   - 检查数据库索引
   - 优化查询语句

3. **前端页面加载慢**
   - 压缩静态资源
   - 启用浏览器缓存

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交变更
4. 编写测试
5. 创建Pull Request

---

*最后更新: 2025-11-06*