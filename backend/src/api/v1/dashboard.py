"""
仪表盘API端点

提供仪表盘统计数据和可视化信息。
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from ..deps import get_db
from ...models.database import get_db as get_db_session
from ...models.product import Product
from ...models.category import Category
from ...models.supplier import Supplier

# 创建路由器
router = APIRouter()


@router.get("/stats", summary="获取仪表盘统计数据")
async def get_dashboard_stats(db: Session = Depends(get_db_session)):
    """获取仪表盘的统计数据"""
    try:
        # 获取产品总数
        total_products = db.query(Product).count()

        # 获取分类总数
        total_categories = db.query(Category).count()

        # 获取供应商总数
        total_suppliers = db.query(Supplier).count()

        # 计算库存不足和缺货数量
        low_stock_count = db.query(Product).filter(
            Product.current_stock <= Product.minimum_stock,
            Product.current_stock > 0
        ).count()

        out_of_stock_count = db.query(Product).filter(
            Product.current_stock == 0
        ).count()

        # 计算库存总价值
        total_inventory_value = db.query(
            func.sum(Product.purchase_price * Product.current_stock)
        ).scalar() or 0.0

        # 最近交易记录（暂时为空，因为还没有交易实现）
        recent_transactions = []

        return {
            "total_products": total_products,
            "total_categories": total_categories,
            "total_suppliers": total_suppliers,
            "low_stock_count": low_stock_count,
            "out_of_stock_count": out_of_stock_count,
            "total_inventory_value": float(total_inventory_value),
            "recent_transactions": recent_transactions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")