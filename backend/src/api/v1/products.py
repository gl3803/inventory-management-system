"""
产品管理API端点

提供产品的增删改查、搜索和筛选功能。
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional

from ..deps import get_db
from ...models.database import get_db as get_db_session
from ...models.product import Product
from ...models.category import Category
from ...models.supplier import Supplier

# 创建路由器
router = APIRouter()

# Pydantic模型
class ProductCreate(BaseModel):
    product_code: str
    name: str
    description: Optional[str] = None
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None
    purchase_price: float
    suggested_retail_price: float
    current_stock: int = 0
    minimum_stock: int = 10
    location: Optional[str] = None
    notes: Optional[str] = None

class ProductUpdate(BaseModel):
    product_code: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None
    purchase_price: Optional[float] = None
    suggested_retail_price: Optional[float] = None
    current_stock: Optional[int] = None
    minimum_stock: Optional[int] = None
    location: Optional[str] = None
    notes: Optional[str] = None

class ProductResponse(BaseModel):
    id: int
    product_code: str
    name: str
    description: Optional[str]
    category_name: Optional[str]
    supplier_name: Optional[str]
    purchase_price: float
    suggested_retail_price: float
    current_stock: int
    minimum_stock: int
    location: Optional[str]
    notes: Optional[str]

    class Config:
        from_attributes = True


@router.get("/", summary="获取产品列表")
async def get_products(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    size: int = Query(20, ge=1, le=100, description="每页数量，最大100"),
    search: Optional[str] = Query(None, description="搜索关键词（产品编号或名称）"),
    category_id: Optional[int] = Query(None, description="分类ID筛选"),
    supplier_id: Optional[int] = Query(None, description="供应商ID筛选"),
    stock_status: Optional[str] = Query(None, description="库存状态筛选"),
    db: Session = Depends(get_db_session)
):
    """
    分页获取产品列表，支持搜索和筛选
    """
    try:
        query = db.query(Product).join(Category, Product.category_id == Category.id, isouter=True).join(Supplier, Product.supplier_id == Supplier.id, isouter=True)

        # 搜索功能
        if search and search.strip():
            query = query.filter(
                or_(
                    Product.product_code.contains(search.strip()),
                    Product.name.contains(search.strip()),
                    Product.description.contains(search.strip())
                )
            )

        # 分类筛选
        if category_id and category_id > 0:
            query = query.filter(Product.category_id == category_id)

        # 供应商筛选
        if supplier_id and supplier_id > 0:
            query = query.filter(Product.supplier_id == supplier_id)

        # 库存状态筛选
        if stock_status and stock_status.strip():
            if stock_status == "in_stock":
                query = query.filter(Product.current_stock > Product.minimum_stock)
            elif stock_status == "low_stock":
                query = query.filter(
                    Product.current_stock <= Product.minimum_stock,
                    Product.current_stock > 0
                )
            elif stock_status == "out_of_stock":
                query = query.filter(Product.current_stock == 0)

        # 计算总数
        total = query.count()

        # 分页
        offset = (page - 1) * size
        products = query.offset(offset).limit(size).all()

        # 构建返回数据
        items = []
        for product in products:
            items.append({
                "id": product.id,
                "product_code": product.product_code,
                "name": product.name,
                "description": product.description,
                "category_name": product.category.name if product.category else None,
                "supplier_name": product.supplier.name if product.supplier else None,
                "purchase_price": float(product.purchase_price),
                "suggested_retail_price": float(product.suggested_retail_price),
                "current_stock": product.current_stock,
                "minimum_stock": product.minimum_stock,
                "location": product.location,
                "notes": product.notes
            })

        pages = (total + size - 1) // size  # 向上取整

        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size,
            "pages": pages
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取产品列表失败: {str(e)}")


@router.post("/", summary="创建新产品", response_model=dict)
async def create_product(product: ProductCreate, db: Session = Depends(get_db_session)):
    """创建新的库存产品"""
    try:
        # 检查产品编号是否已存在
        existing_product = db.query(Product).filter(Product.product_code == product.product_code).first()
        if existing_product:
            raise HTTPException(status_code=400, detail=f"产品编号 '{product.product_code}' 已存在")

        # 检查分类是否存在
        if product.category_id:
            category = db.query(Category).filter(Category.id == product.category_id).first()
            if not category:
                raise HTTPException(status_code=400, detail=f"分类ID {product.category_id} 不存在")

        # 检查供应商是否存在
        if product.supplier_id:
            supplier = db.query(Supplier).filter(Supplier.id == product.supplier_id).first()
            if not supplier:
                raise HTTPException(status_code=400, detail=f"供应商ID {product.supplier_id} 不存在")

        # 创建新产品
        new_product = Product(
            product_code=product.product_code,
            name=product.name,
            description=product.description,
            category_id=product.category_id,
            supplier_id=product.supplier_id,
            purchase_price=product.purchase_price,
            suggested_retail_price=product.suggested_retail_price,
            current_stock=product.current_stock,
            minimum_stock=product.minimum_stock,
            location=product.location,
            notes=product.notes
        )

        db.add(new_product)
        db.commit()
        db.refresh(new_product)

        # 返回创建的产品信息
        result = {
            "id": new_product.id,
            "product_code": new_product.product_code,
            "name": new_product.name,
            "description": new_product.description,
            "category_name": new_product.category.name if new_product.category else None,
            "supplier_name": new_product.supplier.name if new_product.supplier else None,
            "purchase_price": float(new_product.purchase_price),
            "suggested_retail_price": float(new_product.suggested_retail_price),
            "current_stock": new_product.current_stock,
            "minimum_stock": new_product.minimum_stock,
            "location": new_product.location,
            "notes": new_product.notes
        }

        return result

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建产品失败: {str(e)}")


@router.get("/{product_id}", summary="获取产品详情", response_model=dict)
async def get_product(product_id: int, db: Session = Depends(get_db_session)):
    """获取指定产品的详细信息"""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"产品ID {product_id} 不存在")

        result = {
            "id": product.id,
            "product_code": product.product_code,
            "name": product.name,
            "description": product.description,
            "category_name": product.category.name if product.category else None,
            "supplier_name": product.supplier.name if product.supplier else None,
            "purchase_price": float(product.purchase_price),
            "suggested_retail_price": float(product.suggested_retail_price),
            "current_stock": product.current_stock,
            "minimum_stock": product.minimum_stock,
            "location": product.location,
            "notes": product.notes
        }

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取产品详情失败: {str(e)}")


@router.put("/{product_id}", summary="更新产品信息", response_model=dict)
async def update_product(product_id: int, product_update: ProductUpdate, db: Session = Depends(get_db_session)):
    """更新指定产品的信息"""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"产品ID {product_id} 不存在")

        # 检查产品编号是否与其他产品冲突
        if product_update.product_code and product_update.product_code != product.product_code:
            existing_product = db.query(Product).filter(
                Product.product_code == product_update.product_code,
                Product.id != product_id
            ).first()
            if existing_product:
                raise HTTPException(status_code=400, detail=f"产品编号 '{product_update.product_code}' 已被其他产品使用")

        # 检查分类是否存在
        if product_update.category_id is not None:
            if product_update.category_id == 0:
                product_update.category_id = None
            elif product_update.category_id:
                category = db.query(Category).filter(Category.id == product_update.category_id).first()
                if not category:
                    raise HTTPException(status_code=400, detail=f"分类ID {product_update.category_id} 不存在")

        # 检查供应商是否存在
        if product_update.supplier_id is not None:
            if product_update.supplier_id == 0:
                product_update.supplier_id = None
            elif product_update.supplier_id:
                supplier = db.query(Supplier).filter(Supplier.id == product_update.supplier_id).first()
                if not supplier:
                    raise HTTPException(status_code=400, detail=f"供应商ID {product_update.supplier_id} 不存在")

        # 更新产品字段
        update_data = product_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)

        db.commit()
        db.refresh(product)

        result = {
            "id": product.id,
            "product_code": product.product_code,
            "name": product.name,
            "description": product.description,
            "category_name": product.category.name if product.category else None,
            "supplier_name": product.supplier.name if product.supplier else None,
            "purchase_price": float(product.purchase_price),
            "suggested_retail_price": float(product.suggested_retail_price),
            "current_stock": product.current_stock,
            "minimum_stock": product.minimum_stock,
            "location": product.location,
            "notes": product.notes
        }

        return result

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新产品失败: {str(e)}")


@router.delete("/{product_id}", summary="删除产品", response_model=dict)
async def delete_product(product_id: int, db: Session = Depends(get_db_session)):
    """删除指定的产品"""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"产品ID {product_id} 不存在")

        # 删除产品
        db.delete(product)
        db.commit()

        return {"message": f"产品 '{product.name}' (ID: {product_id}) 已成功删除"}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除产品失败: {str(e)}")


@router.get("/search/", summary="高级产品搜索", response_model=dict)
async def search_products(
    q: str = Query(..., description="搜索查询"),
    fields: Optional[str] = Query(None, description="搜索字段，逗号分隔"),
    limit: int = Query(50, ge=1, le=200, description="结果数量限制"),
    db: Session = Depends(get_db_session)
):
    """
    支持多字段组合搜索
    """
    try:
        if not q.strip():
            raise HTTPException(status_code=400, detail="搜索查询不能为空")

        # 默认搜索字段
        search_fields = ['product_code', 'name', 'description']
        if fields and fields.strip():
            search_fields = [field.strip() for field in fields.split(',') if field.strip()]
            # 验证字段名
            valid_fields = ['product_code', 'name', 'description', 'location', 'notes']
            for field in search_fields:
                if field not in valid_fields:
                    raise HTTPException(status_code=400, detail=f"无效的搜索字段: {field}")

        # 构建搜索查询
        query = db.query(Product).join(Category, Product.category_id == Category.id, isouter=True).join(Supplier, Product.supplier_id == Supplier.id, isouter=True)

        search_conditions = []
        search_term = q.strip()

        for field in search_fields:
            if hasattr(Product, field):
                search_conditions.append(getattr(Product, field).contains(search_term))

        if search_conditions:
            from sqlalchemy import or_
            query = query.filter(or_(*search_conditions))

        # 限制结果数量
        query = query.limit(limit)
        products = query.all()

        # 构建返回结果
        results = []
        for product in products:
            result = {
                "id": product.id,
                "product_code": product.product_code,
                "name": product.name,
                "description": product.description,
                "category_name": product.category.name if product.category else None,
                "supplier_name": product.supplier.name if product.supplier else None,
                "purchase_price": float(product.purchase_price),
                "suggested_retail_price": float(product.suggested_retail_price),
                "current_stock": product.current_stock,
                "minimum_stock": product.minimum_stock,
                "location": product.location,
                "notes": product.notes
            }
            results.append(result)

        return {
            "results": results,
            "total": len(results),
            "query": search_term,
            "fields": search_fields,
            "limit": limit
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")