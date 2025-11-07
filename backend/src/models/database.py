"""
数据库连接和配置模块

提供数据库连接、会话管理和初始化功能。
"""

import os
from sqlalchemy import create_engine, MetaData, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 数据库文件路径
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "../../../data/inventory.db")
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,  # SQLite需要
        "timeout": 20  # 超时时间
    },
    poolclass=StaticPool,
    echo=False  # 设置为True可以看到SQL语句
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类
Base = declarative_base()

# 元数据
metadata = MetaData()


def get_db():
    """
    获取数据库会话

    Yields:
        Session: 数据库会话对象
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    初始化数据库，创建所有表
    """
    # 确保数据目录存在
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    # 配置SQLite性能优化
    with engine.connect() as conn:
        # 启用外键约束
        conn.execute(text("PRAGMA foreign_keys = ON"))
        # 性能优化设置
        conn.execute(text("PRAGMA journal_mode = WAL"))
        conn.execute(text("PRAGMA synchronous = NORMAL"))
        conn.execute(text("PRAGMA cache_size = -20000"))
        conn.execute(text("PRAGMA temp_store = memory"))
        conn.execute(text("PRAGMA mmap_size = 134217728"))
        conn.execute(text("PRAGMA encoding = 'UTF-8'"))
        conn.commit()

    # 导入所有模型以确保它们被注册
    from . import product, category, supplier

    # 创建所有表
    Base.metadata.create_all(bind=engine)

    # 检查是否需要创建示例数据
    from .category import Category
    from .supplier import Supplier
    from .product import Product

    db = SessionLocal()
    try:
        # 检查是否已有数据
        if db.query(Category).count() == 0:
            print("创建示例分类数据...")
            categories = [
                Category(name="电子产品", description="各类电子设备和配件"),
                Category(name="办公用品", description="办公所需的各类用品"),
                Category(name="日用品", description="日常使用的各类商品")
            ]
            db.add_all(categories)
            db.commit()

        if db.query(Supplier).count() == 0:
            print("创建示例供应商数据...")
            suppliers = [
                Supplier(
                    name="科技供应商",
                    contact_person="张经理",
                    phone="400-123-4567",
                    email="contact@tech-supplier.com",
                    address="北京市朝阳区科技园区1号",
                    lead_time=7
                ),
                Supplier(
                    name="办公用品供应商",
                    contact_person="李经理",
                    phone="400-234-5678",
                    email="contact@office-supplier.com",
                    address="上海市浦东新区商务区2号",
                    lead_time=5
                )
            ]
            db.add_all(suppliers)
            db.commit()

        if db.query(Product).count() == 0:
            print("创建示例产品数据...")
            # 刷新会话以确保获取最新ID
            db.flush()

            # 获取分类和供应商
            electronics = db.query(Category).filter_by(name="电子产品").first()
            office = db.query(Category).filter_by(name="办公用品").first()
            daily = db.query(Category).filter_by(name="日用品").first()
            tech_supplier = db.query(Supplier).filter_by(name="科技供应商").first()
            office_supplier = db.query(Supplier).filter_by(name="办公用品供应商").first()

            # 验证是否找到了所有必需的关联数据
            if not all([electronics, office, daily, tech_supplier, office_supplier]):
                print("创建分类和供应商数据...")
                # 如果没有找到，重新创建
                if not electronics:
                    electronics = Category(name="电子产品", description="各类电子设备和配件")
                    db.add(electronics)
                if not office:
                    office = Category(name="办公用品", description="办公所需的各类用品")
                    db.add(office)
                if not daily:
                    daily = Category(name="日用品", description="日常使用的各类商品")
                    db.add(daily)
                if not tech_supplier:
                    tech_supplier = Supplier(
                        name="科技供应商",
                        contact_person="张经理",
                        phone="400-123-4567",
                        email="contact@tech-supplier.com",
                        address="北京市朝阳区科技园区1号",
                        lead_time=7
                    )
                    db.add(tech_supplier)
                if not office_supplier:
                    office_supplier = Supplier(
                        name="办公用品供应商",
                        contact_person="李经理",
                        phone="400-234-5678",
                        email="contact@office-supplier.com",
                        address="上海市浦东新区商务区2号",
                        lead_time=5
                    )
                    db.add(office_supplier)

                db.commit()
                db.flush()

            products = [
                Product(
                    product_code="P001",
                    name="笔记本电脑",
                    description="高性能商务笔记本电脑",
                    category_id=electronics.id,
                    supplier_id=tech_supplier.id,
                    purchase_price=4500.00,
                    suggested_retail_price=6999.00,
                    current_stock=15,
                    minimum_stock=5,
                    location="A区-1-1",
                    notes="2024年新款，内存16GB，固态512GB"
                ),
                Product(
                    product_code="P002",
                    name="无线鼠标",
                    description="人体工程学无线鼠标",
                    category_id=electronics.id,
                    supplier_id=tech_supplier.id,
                    purchase_price=45.00,
                    suggested_retail_price=89.00,
                    current_stock=50,
                    minimum_stock=20,
                    location="A区-2-3",
                    notes="静音设计，2.4G无线连接"
                ),
                Product(
                    product_code="P003",
                    name="A4打印纸",
                    description="70g标准A4复印纸",
                    category_id=office.id,
                    supplier_id=office_supplier.id,
                    purchase_price=18.50,
                    suggested_retail_price=25.00,
                    current_stock=3,
                    minimum_stock=10,
                    location="B区-1-1",
                    notes="500张/包"
                ),
                Product(
                    product_code="P004",
                    name="圆珠笔",
                    description="蓝色油墨圆珠笔",
                    category_id=office.id,
                    supplier_id=office_supplier.id,
                    purchase_price=1.20,
                    suggested_retail_price=2.50,
                    current_stock=0,
                    minimum_stock=50,
                    location="B区-2-2",
                    notes="12支/盒"
                ),
                Product(
                    product_code="P005",
                    name="洗衣液",
                    description="家用洗衣液2L装",
                    category_id=daily.id,
                    supplier_id=tech_supplier.id,
                    purchase_price=25.00,
                    suggested_retail_price=39.00,
                    current_stock=8,
                    minimum_stock=5,
                    location="C区-1-3",
                    notes="浓缩配方，适用机洗手洗"
                )
            ]
            db.add_all(products)
            db.commit()
            print("示例数据创建完成")

    except Exception as e:
        print(f"创建示例数据失败: {e}")
        db.rollback()
    finally:
        db.close()

    print("数据库初始化完成")


def create_tables():
    """创建所有表"""
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """删除所有表（谨慎使用）"""
    Base.metadata.drop_all(bind=engine)