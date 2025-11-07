"""
数据模型包

导入所有数据模型以确保它们被注册到Base.metadata中。
"""

from .database import Base, get_db, init_db, create_tables, drop_tables
from .product import Product
from .category import Category
from .supplier import Supplier
from .inventory_transaction import InventoryTransaction

__all__ = [
    "Base",
    "get_db",
    "init_db",
    "create_tables",
    "drop_tables",
    "Product",
    "Category",
    "Supplier",
    "InventoryTransaction"
]