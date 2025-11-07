"""
分类管理API端点

提供产品分类的增删改查功能。
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional

from ..deps import get_db
from ...models.database import get_db as get_db_session
from ...models.category import Category

# 创建路由器
router = APIRouter()

# Pydantic模型
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None


@router.get("/", summary="获取分类列表")
async def get_categories(db: Session = Depends(get_db_session)):
    """获取所有产品分类"""
    try:
        categories = db.query(Category).all()
        return [category.to_dict() for category in categories]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分类列表失败: {str(e)}")


@router.post("/", summary="创建新分类", response_model=dict)
async def create_category(category: CategoryCreate, db: Session = Depends(get_db_session)):
    """创建新的产品分类"""
    try:
        # 检查分类名称是否已存在
        existing_category = db.query(Category).filter(Category.name == category.name).first()
        if existing_category:
            raise HTTPException(status_code=400, detail=f"分类名称 '{category.name}' 已存在")

        # 创建新分类
        new_category = Category(
            name=category.name,
            description=category.description,
            parent_id=category.parent_id
        )

        db.add(new_category)
        db.commit()
        db.refresh(new_category)

        return new_category.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建分类失败: {str(e)}")


@router.get("/{category_id}", summary="获取分类详情", response_model=dict)
async def get_category(category_id: int, db: Session = Depends(get_db_session)):
    """获取指定分类的详细信息"""
    try:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail=f"分类ID {category_id} 不存在")

        return category.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分类详情失败: {str(e)}")


@router.put("/{category_id}", summary="更新分类信息", response_model=dict)
async def update_category(category_id: int, category_update: CategoryUpdate, db: Session = Depends(get_db_session)):
    """更新指定分类的信息"""
    try:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail=f"分类ID {category_id} 不存在")

        # 检查分类名称是否与其他分类冲突
        if category_update.name and category_update.name != category.name:
            existing_category = db.query(Category).filter(
                Category.name == category_update.name,
                Category.id != category_id
            ).first()
            if existing_category:
                raise HTTPException(status_code=400, detail=f"分类名称 '{category_update.name}' 已被其他分类使用")

        # 更新分类字段
        update_data = category_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)

        db.commit()
        db.refresh(category)

        return category.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新分类失败: {str(e)}")


@router.delete("/{category_id}", summary="删除分类", response_model=dict)
async def delete_category(category_id: int, db: Session = Depends(get_db_session)):
    """删除指定的分类"""
    try:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail=f"分类ID {category_id} 不存在")

        # 检查是否有产品使用此分类
        from ...models.product import Product
        products_using_category = db.query(Product).filter(Product.category_id == category_id).count()
        if products_using_category > 0:
            raise HTTPException(
                status_code=400,
                detail=f"无法删除分类 '{category.name}'，因为有 {products_using_category} 个产品正在使用此分类"
            )

        # 删除分类
        db.delete(category)
        db.commit()

        return {"message": f"分类 '{category.name}' (ID: {category_id}) 已成功删除"}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除分类失败: {str(e)}")