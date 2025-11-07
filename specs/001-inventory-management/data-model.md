# 数据模型设计：库存管理系统

**功能分支**: `001-inventory-management`
**创建时间**: 2025-11-06
**状态**: 已完成
**技术栈**: Python 3.12+ + FastAPI + SQLite 3.x
**数据库**: SQLite 3.x

## 数据库架构

### 数据库: SQLite
- 文件位置: `data/inventory.db`
- 字符集: UTF-8 (支持中文)
- 外键约束: 启用
- WAL模式: 启用 (提升并发性能)

## 核心实体

### 1. 产品表 (products)

**描述**: 存储所有库存产品的详细信息

```sql
CREATE TABLE products (
    -- 主键
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- 基本信息字段
    product_code VARCHAR(50) NOT NULL UNIQUE COLLATE NOCASE,           -- 产品编号（唯一，不区分大小写）
    name VARCHAR(200) NOT NULL,                                       -- 产品名称
    description TEXT,                                                 -- 产品描述

    -- 关联字段
    category_id INTEGER NOT NULL,                                     -- 分类ID（外键）
    supplier_id INTEGER NOT NULL,                                     -- 供应商ID（外键）

    -- 价格字段
    purchase_price DECIMAL(10, 2) NOT NULL CHECK (purchase_price >= 0),   -- 进货价
    suggested_retail_price DECIMAL(10, 2) NOT NULL CHECK (suggested_retail_price >= 0),  -- 建议售价

    -- 库存字段
    current_stock INTEGER NOT NULL DEFAULT 0 CHECK (current_stock >= 0),    -- 当前库存
    minimum_stock INTEGER NOT NULL DEFAULT 10 CHECK (minimum_stock >= 0),   -- 最低库存
    location VARCHAR(100),                                           -- 存储位置

    -- 附加信息
    notes TEXT,                                                       -- 备注
    is_active BOOLEAN DEFAULT TRUE,                                   -- 是否启用（软删除）

    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                   -- 创建时间
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                   -- 更新时间

    -- 外键约束
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE RESTRICT,

    -- 检查约束
    CHECK (suggested_retail_price >= purchase_price)
);

-- 产品表索引
CREATE UNIQUE INDEX idx_products_code ON products(product_code COLLATE NOCASE);
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_name_lower ON products(LOWER(name));
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_supplier ON products(supplier_id);
CREATE INDEX idx_products_stock ON products(current_stock);
CREATE INDEX idx_products_minstock ON products(minimum_stock);
CREATE INDEX idx_products_stock_status ON products(current_stock, minimum_stock);
CREATE INDEX idx_products_category_stock ON products(category_id, current_stock DESC);
CREATE INDEX idx_products_active ON products(is_active, created_at DESC);

-- 全文搜索索引
CREATE VIRTUAL TABLE products_fts USING fts5(
    product_code,
    name,
    description,
    notes,
    content='products',
    content_rowid='id',
    tokenize='porter unicode61'
);

-- 全文搜索触发器
CREATE TRIGGER products_fts_insert AFTER INSERT ON products BEGIN
    INSERT INTO products_fts(rowid, product_code, name, description, notes)
    VALUES (new.id, new.product_code, new.name, new.description, new.notes);
END;

CREATE TRIGGER products_fts_update AFTER UPDATE ON products BEGIN
    DELETE FROM products_fts WHERE rowid = old.id;
    INSERT INTO products_fts(rowid, product_code, name, description, notes)
    VALUES (new.id, new.product_code, new.name, new.description, new.notes);
END;

CREATE TRIGGER products_fts_delete AFTER DELETE ON products BEGIN
    DELETE FROM products_fts WHERE rowid = old.id;
END;

-- 自动更新时间戳触发器
CREATE TRIGGER products_updated_at AFTER UPDATE ON products BEGIN
    UPDATE products SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
```

**验证规则**:
- product_code: 必填，唯一，长度1-50字符
- name: 必填，长度1-200字符
- purchase_price: 必须≥0，最大值99999999.99
- suggested_retail_price: 必须≥0，最大值99999999.99
- current_stock: 必须≥0
- minimum_stock: 必须≥0

### 2. 产品分类表 (categories)

**描述**: 产品分类组织

```sql
CREATE TABLE categories (
    -- 主键
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- 基本信息字段
    name VARCHAR(100) NOT NULL UNIQUE COLLATE NOCASE,              -- 分类名称
    description TEXT,                                               -- 分类描述
    parent_id INTEGER,                                             -- 父分类ID（支持层级分类）
    sort_order INTEGER DEFAULT 0,                                  -- 排序序号

    -- 状态字段
    is_active BOOLEAN DEFAULT TRUE,                                -- 是否启用

    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                -- 创建时间
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                -- 更新时间

    -- 外键约束（自引用）
    FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE SET NULL,

    -- 检查约束：不能自引用
    CHECK (id != parent_id)
);

-- 分类表索引
CREATE UNIQUE INDEX idx_categories_name ON categories(name COLLATE NOCASE);
CREATE INDEX idx_categories_parent ON categories(parent_id);
CREATE INDEX idx_categories_active ON categories(is_active);
CREATE INDEX idx_categories_sort ON categories(parent_id, sort_order);

-- 自动更新时间戳触发器
CREATE TRIGGER categories_updated_at AFTER UPDATE ON categories BEGIN
    UPDATE categories SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
```

**验证规则**:
- name: 必填，唯一，长度1-100字符

### 3. 供应商表 (suppliers)

**描述**: 供应商信息管理

```sql
CREATE TABLE suppliers (
    -- 主键
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- 基本信息字段
    name VARCHAR(200) NOT NULL UNIQUE COLLATE NOCASE,              -- 供应商名称
    contact_person VARCHAR(100),                                   -- 联系人
    phone VARCHAR(50),                                             -- 电话号码
    email VARCHAR(255),                                            -- 邮箱地址
    address TEXT,                                                  -- 地址
    website VARCHAR(255),                                          -- 网站

    -- 业务信息
    lead_time_days INTEGER DEFAULT 7 CHECK (lead_time_days >= 0),  -- 交货周期（天）
    payment_terms VARCHAR(100),                                    -- 付款条件
    notes TEXT,                                                    -- 备注

    -- 状态字段
    is_active BOOLEAN DEFAULT TRUE,                                -- 是否启用

    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                -- 创建时间
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                -- 更新时间
);

-- 供应商表索引
CREATE UNIQUE INDEX idx_suppliers_name ON suppliers(name COLLATE NOCASE);
CREATE INDEX idx_suppliers_phone ON suppliers(phone);
CREATE INDEX idx_suppliers_email ON suppliers(email);
CREATE INDEX idx_suppliers_active ON suppliers(is_active);

-- 自动更新时间戳触发器
CREATE TRIGGER suppliers_updated_at AFTER UPDATE ON suppliers BEGIN
    UPDATE suppliers SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
```

**验证规则**:
- name: 必填，唯一，长度1-200字符
- email: 如果提供，必须是有效邮箱格式
- lead_time: 必须≥0

### 4. 库存变动记录表 (inventory_transactions)

**描述**: 记录所有库存变动历史

```sql
CREATE TABLE inventory_transactions (
    -- 主键
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- 关联字段
    product_id INTEGER NOT NULL,                                   -- 产品ID（外键）

    -- 变动信息
    transaction_type VARCHAR(20) NOT NULL,                         -- 变动类型（入库、出库、调整、盘点）
    quantity_change INTEGER NOT NULL,                              -- 数量变化（正数入库，负数出库）
    quantity_before INTEGER NOT NULL,                              -- 变动前数量
    quantity_after INTEGER NOT NULL,                               -- 变动后数量

    -- 关联信息
    reference_number VARCHAR(100),                                 -- 参考单号
    batch_number VARCHAR(100),                                     -- 批次号
    expiry_date DATE,                                              -- 过期日期（如适用）

    -- 描述和备注
    description TEXT,                                              -- 变动描述
    notes TEXT,                                                    -- 备注

    -- 系统字段
    created_by VARCHAR(100),                                       -- 操作人（系统或用户）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                -- 创建时间

    -- 外键约束
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,

    -- 检查约束
    CHECK (transaction_type IN ('入库', '出库', '调整', '盘点', '退货', '报废')),
    CHECK (quantity_after = quantity_before + quantity_change)
);

-- 库存变动表索引
CREATE INDEX idx_transactions_product ON inventory_transactions(product_id);
CREATE INDEX idx_transactions_type ON inventory_transactions(transaction_type);
CREATE INDEX idx_transactions_date ON inventory_transactions(created_at DESC);
CREATE INDEX idx_transactions_product_date ON inventory_transactions(product_id, created_at DESC);
CREATE INDEX idx_transactions_reference ON inventory_transactions(reference_number);
CREATE INDEX idx_transactions_batch ON inventory_transactions(batch_number);
```

**验证规则**:
- transaction_type: 必须是 'IN', 'OUT', 'ADJUST' 之一
- quantity: 必须>0
- reason: 必填，长度1-500字符

## 数据完整性约束

### 业务规则
1. **产品编号唯一性**: 每个产品必须有唯一的产品编号
2. **库存非负**: 当前库存数量不能为负数
3. **价格非负**: 进货价和售价不能为负数
4. **分类层级**: 分类支持最多3层嵌套
5. **供应商关联**: 删除供应商前必须确保没有关联的产品

### 触发器

```sql
-- 更新产品修改时间
CREATE TRIGGER update_products_updated_at
    AFTER UPDATE ON products
    FOR EACH ROW
BEGIN
    UPDATE products SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- 库存变动记录
CREATE TRIGGER log_inventory_change
    AFTER UPDATE OF current_stock ON products
    FOR EACH ROW
    WHEN OLD.current_stock != NEW.current_stock
BEGIN
    INSERT INTO inventory_transactions (product_id, transaction_type, quantity, reason, created_by)
    VALUES (NEW.id, 'ADJUST', NEW.current_stock - OLD.current_stock, '库存调整', '系统自动');
END;
```

## 数据关系图

```
categories (1) ←→ (*) products
suppliers (1) ←→ (*) products
products (1) ←→ (*) inventory_transactions
```

## 初始数据

### 默认分类
```sql
INSERT INTO categories (name, description) VALUES
('电子产品', '各类电子设备和配件'),
('办公用品', '办公所需的各类用品'),
('日用品', '日常使用的各类商品'),
('食品饮料', '各类食品和饮料');
```

### 默认供应商
```sql
INSERT INTO suppliers (name, contact_person, phone, email) VALUES
('默认供应商', '采购部', '400-000-0000', 'purchase@default.com');
```

## 数据迁移策略

### 版本控制
- 使用Alembic进行数据库版本管理
- 每个功能变更包含相应的数据库迁移
- 支持向前和向后迁移

### 备份策略
- 每日自动备份数据库文件
- 导出CSV格式的完整数据备份
- 支持从备份恢复数据

## 性能优化策略

### 1. 数据库配置优化

```sql
-- SQLite 性能优化设置
PRAGMA journal_mode = WAL;              -- 启用WAL模式，提高并发性能
PRAGMA synchronous = NORMAL;            -- 平衡性能和安全性
PRAGMA cache_size = -20000;             -- 20MB缓存
PRAGMA temp_store = memory;             -- 临时表存储在内存
PRAGMA mmap_size = 134217728;           -- 128MB内存映射
PRAGMA page_size = 4096;                -- 页面大小优化
PRAGMA foreign_keys = ON;               -- 启用外键约束
PRAGMA wal_autocheckpoint = 1000;       -- 自动检查点
PRAGMA encoding = 'UTF-8';              -- UTF-8编码支持中文
```

### 2. 索引设计策略

```sql
-- 复合索引（针对常用查询模式）
CREATE INDEX idx_products_category_active ON products(category_id, is_active);
CREATE INDEX idx_products_supplier_active ON products(supplier_id, is_active);
CREATE INDEX idx_products_active_stock ON products(is_active, current_stock DESC);
CREATE INDEX idx_products_search ON products(product_code, name, current_stock);

-- 分类树查询优化
CREATE INDEX idx_categories_parent_active ON categories(parent_id, is_active);

-- 库存变动查询优化
CREATE INDEX idx_transactions_product_type_date ON inventory_transactions(product_id, transaction_type, created_at DESC);
```

### 3. 查询优化模式

```sql
-- 常用查询模式优化

-- 1. 产品列表查询（带分页和筛选）
SELECT p.*, c.name as category_name, s.name as supplier_name
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN suppliers s ON p.supplier_id = s.id
WHERE p.is_active = TRUE
  AND (?1 = '' OR p.name LIKE ?1 OR p.product_code LIKE ?1)
  AND (?2 = 0 OR p.category_id = ?2)
  AND (?3 = 0 OR p.supplier_id = ?3)
ORDER BY p.created_at DESC
LIMIT ?4 OFFSET ?5;

-- 2. 库存状态统计
SELECT
    COUNT(*) as total_products,
    SUM(CASE WHEN current_stock = 0 THEN 1 ELSE 0 END) as out_of_stock,
    SUM(CASE WHEN current_stock <= minimum_stock AND current_stock > 0 THEN 1 ELSE 0 END) as low_stock,
    SUM(current_stock * purchase_price) as total_value
FROM products
WHERE is_active = TRUE;

-- 3. 产品搜索（全文搜索）
SELECT p.*, c.name as category_name, s.name as supplier_name,
       rank
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN suppliers s ON p.supplier_id = s.id
JOIN (
    SELECT rowid, bm25(products_fts) as rank
    FROM products_fts
    WHERE products_fts MATCH ?1
    ORDER BY rank
    LIMIT 50
) search ON p.id = search.rowid
WHERE p.is_active = TRUE
ORDER BY search.rank, p.current_stock DESC;
```

### 4. 性能目标

- **单次查询时间**: <100ms（符合宪章要求）
- **支持数据规模**: 50,000+ 产品记录
- **并发用户**: 10+ 同时用户（WAL模式支持）
- **搜索响应**: <2秒（包括复杂搜索条件）

## 数据验证层

### 应用层验证 (Python)
- 使用Pydantic模型进行输入验证
- 实现自定义验证器
- 提供中文错误消息

### 数据库层验证
- CHECK约束确保数据完整性
- 外键约束维护关系完整性
- 触发器自动维护审计日志

## 导入导出格式

### CSV导入格式
```
产品编号,产品名称,分类,供应商,进货价,建议售价,库存,最低库存,位置,备注
P001,笔记本电脑,电子产品,供应商A,3000.00,4500.00,50,10,A区,高配置型号
```

### 导出格式
- 支持完整数据导出
- 支持按分类筛选导出
- 包含库存变动历史记录

## 安全考虑

### 数据保护
- 敏感信息加密存储
- 定期数据备份验证
- 访问日志记录

### 数据完整性
- 事务性操作确保数据一致性
- 并发控制防止数据冲突
- 错误处理和回滚机制