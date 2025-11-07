"""
创建初始种子数据
"""

from .models.database import SessionLocal
from .models.category import Category
from .models.supplier import Supplier
from .models.product import Product

def create_sample_data():
    """创建示例数据"""
    db = SessionLocal()

    try:
        # 创建示例分类
        electronics = Category(name="电子产品", description="各类电子设备和配件")
        office = Category(name="办公用品", description="办公所需的各类用品")
        daily = Category(name="日用品", description="日常使用的各类商品")

        db.add_all([electronics, office, daily])
        db.commit()
        db.refresh_all([electronics, office, daily])

        # 创建示例供应商
        supplier1 = Supplier(
            name="科技供应商",
            contact_person="张经理",
            phone="400-123-4567",
            email="contact@tech-supplier.com",
            address="北京市朝阳区科技园区1号",
            lead_time=7
        )

        supplier2 = Supplier(
            name="办公用品供应商",
            contact_person="李经理",
            phone="400-234-5678",
            email="contact@office-supplier.com",
            address="上海市浦东新区商务区2号",
            lead_time=5
        )

        db.add_all([supplier1, supplier2])
        db.commit()
        db.refresh_all([supplier1, supplier2])

        # 创建示例产品
        products = [
            Product(
                product_code="P001",
                name="笔记本电脑",
                description="高性能商务笔记本电脑",
                category_id=electronics.id,
                supplier_id=supplier1.id,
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
                supplier_id=supplier1.id,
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
                supplier_id=supplier2.id,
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
                supplier_id=supplier2.id,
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
                supplier_id=supplier1.id,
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

        print("✅ 示例数据创建成功！")
        print(f"创建了 {len(products)} 个产品")
        print(f"创建了 3 个分类")
        print(f"创建了 2 个供应商")

    except Exception as e:
        db.rollback()
        print(f"❌ 创建示例数据失败: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()