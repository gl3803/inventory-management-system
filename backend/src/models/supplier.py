"""
供应商数据模型

定义供应商的数据库表结构。
"""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class Supplier(Base):
    """供应商模型"""
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="供应商ID")
    name = Column(String(200), nullable=False, unique=True, comment="供应商名称")
    contact_person = Column(String(100), comment="联系人")
    phone = Column(String(50), comment="电话")
    email = Column(String(100), comment="邮箱")
    address = Column(Text, comment="地址")
    lead_time = Column(Integer, default=7, comment="交货时间(天)")
    notes = Column(Text, comment="备注")
    created_at = Column(TIMESTAMP, default=datetime.utcnow, comment="创建时间")

    # 关系定义
    products = relationship("Product", back_populates="supplier")

    def __repr__(self):
        return f"<Supplier(id={self.id}, name={self.name})>"

    @property
    def product_count(self):
        """获取该供应商的产品数量"""
        return len(self.products) if self.products else 0

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "contact_person": self.contact_person,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "lead_time": self.lead_time,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "product_count": self.product_count
        }