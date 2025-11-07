"""
产品数据模型

定义产品相关的数据库表结构和关系。
"""

from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class Product(Base):
    """产品模型"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="产品ID")
    product_code = Column(String(50), nullable=False, unique=True, comment="产品编号")
    name = Column(String(200), nullable=False, comment="产品名称")
    description = Column(Text, comment="产品描述")

    # 外键关系
    category_id = Column(Integer, ForeignKey("categories.id"), comment="分类ID")
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), comment="供应商ID")

    # 价格信息
    purchase_price = Column(DECIMAL(10, 2), nullable=False, comment="进货价")
    suggested_retail_price = Column(DECIMAL(10, 2), nullable=False, comment="建议零售价")

    # 库存信息
    current_stock = Column(Integer, nullable=False, default=0, comment="当前库存数量")
    minimum_stock = Column(Integer, nullable=False, default=10, comment="最低库存水平")

    # 其他信息
    location = Column(String(100), comment="存储位置")
    notes = Column(Text, comment="备注")

    # 时间戳
    created_at = Column(TIMESTAMP, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关系定义
    category = relationship("Category", back_populates="products")
    supplier = relationship("Supplier", back_populates="products")
    inventory_transactions = relationship("InventoryTransaction", back_populates="product")

    def __repr__(self):
        return f"<Product(id={self.id}, code={self.product_code}, name={self.name})>"

    @property
    def stock_status(self):
        """获取库存状态"""
        if self.current_stock == 0:
            return "out_of_stock"
        elif self.current_stock <= self.minimum_stock:
            return "low_stock"
        else:
            return "in_stock"

    @property
    def total_value(self):
        """计算库存总价值"""
        return float(self.purchase_price) * self.current_stock

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "product_code": self.product_code,
            "name": self.name,
            "description": self.description,
            "category_id": self.category_id,
            "supplier_id": self.supplier_id,
            "purchase_price": float(self.purchase_price) if self.purchase_price else 0,
            "suggested_retail_price": float(self.suggested_retail_price) if self.suggested_retail_price else 0,
            "current_stock": self.current_stock,
            "minimum_stock": self.minimum_stock,
            "location": self.location,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "stock_status": self.stock_status
        }