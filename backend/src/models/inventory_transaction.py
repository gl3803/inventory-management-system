"""
库存变动记录数据模型

定义库存变动历史的数据库表结构。
"""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class InventoryTransaction(Base):
    """库存变动记录模型"""
    __tablename__ = "inventory_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="交易ID")
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, comment="产品ID")
    transaction_type = Column(String(20), nullable=False, comment="变动类型")
    quantity = Column(Integer, nullable=False, comment="变动数量")
    reference_number = Column(String(100), comment="参考编号")
    reason = Column(Text, nullable=False, comment="变动原因")
    created_at = Column(TIMESTAMP, default=datetime.utcnow, comment="创建时间")
    created_by = Column(String(100), default="系统用户", comment="操作人")

    # 关系定义
    product = relationship("Product", back_populates="inventory_transactions")

    def __repr__(self):
        return f"<InventoryTransaction(id={self.id}, type={self.transaction_type}, quantity={self.quantity})>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "product_id": self.product_id,
            "transaction_type": self.transaction_type,
            "quantity": self.quantity,
            "reference_number": self.reference_number,
            "reason": self.reason,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "created_by": self.created_by
        }