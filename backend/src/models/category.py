"""
分类数据模型

定义产品分类的数据库表结构。
"""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class Category(Base):
    """产品分类模型"""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="分类ID")
    name = Column(String(100), nullable=False, unique=True, comment="分类名称")
    description = Column(Text, comment="分类描述")
    parent_id = Column(Integer, ForeignKey("categories.id"), comment="父分类ID")
    created_at = Column(TIMESTAMP, default=datetime.utcnow, comment="创建时间")

    # 关系定义
    parent = relationship("Category", remote_side=[id], back_populates="children")
    children = relationship("Category", back_populates="parent")
    products = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"

    @property
    def product_count(self):
        """获取该分类下的产品数量"""
        return len(self.products) if self.products else 0

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "parent_id": self.parent_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "product_count": self.product_count
        }