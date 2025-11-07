"""
供应商管理API端点

提供供应商的增删改查功能。
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional

from ..deps import get_db
from ...models.database import get_db as get_db_session
from ...models.supplier import Supplier

# 创建路由器
router = APIRouter()

# Pydantic模型
class SupplierCreate(BaseModel):
    name: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    lead_time: Optional[int] = 7
    notes: Optional[str] = None

class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    lead_time: Optional[int] = None
    notes: Optional[str] = None


@router.get("/", summary="获取供应商列表")
async def get_suppliers(db: Session = Depends(get_db_session)):
    """获取所有供应商"""
    try:
        suppliers = db.query(Supplier).all()
        return [supplier.to_dict() for supplier in suppliers]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取供应商列表失败: {str(e)}")


@router.post("/", summary="创建新供应商", response_model=dict)
async def create_supplier(supplier: SupplierCreate, db: Session = Depends(get_db_session)):
    """创建新的供应商"""
    try:
        # 检查供应商名称是否已存在
        existing_supplier = db.query(Supplier).filter(Supplier.name == supplier.name).first()
        if existing_supplier:
            raise HTTPException(status_code=400, detail=f"供应商名称 '{supplier.name}' 已存在")

        # 创建新供应商
        new_supplier = Supplier(
            name=supplier.name,
            contact_person=supplier.contact_person,
            phone=supplier.phone,
            email=supplier.email,
            address=supplier.address,
            lead_time=supplier.lead_time,
            notes=supplier.notes
        )

        db.add(new_supplier)
        db.commit()
        db.refresh(new_supplier)

        return new_supplier.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建供应商失败: {str(e)}")


@router.get("/{supplier_id}", summary="获取供应商详情", response_model=dict)
async def get_supplier(supplier_id: int, db: Session = Depends(get_db_session)):
    """获取指定供应商的详细信息"""
    try:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=404, detail=f"供应商ID {supplier_id} 不存在")

        return supplier.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取供应商详情失败: {str(e)}")


@router.put("/{supplier_id}", summary="更新供应商信息", response_model=dict)
async def update_supplier(supplier_id: int, supplier_update: SupplierUpdate, db: Session = Depends(get_db_session)):
    """更新指定供应商的信息"""
    try:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=404, detail=f"供应商ID {supplier_id} 不存在")

        # 检查供应商名称是否与其他供应商冲突
        if supplier_update.name and supplier_update.name != supplier.name:
            existing_supplier = db.query(Supplier).filter(
                Supplier.name == supplier_update.name,
                Supplier.id != supplier_id
            ).first()
            if existing_supplier:
                raise HTTPException(status_code=400, detail=f"供应商名称 '{supplier_update.name}' 已被其他供应商使用")

        # 更新供应商字段
        update_data = supplier_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(supplier, field, value)

        db.commit()
        db.refresh(supplier)

        return supplier.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新供应商失败: {str(e)}")


@router.delete("/{supplier_id}", summary="删除供应商", response_model=dict)
async def delete_supplier(supplier_id: int, db: Session = Depends(get_db_session)):
    """删除指定的供应商"""
    try:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=404, detail=f"供应商ID {supplier_id} 不存在")

        # 检查是否有产品使用此供应商
        from ...models.product import Product
        products_using_supplier = db.query(Product).filter(Product.supplier_id == supplier_id).count()
        if products_using_supplier > 0:
            raise HTTPException(
                status_code=400,
                detail=f"无法删除供应商 '{supplier.name}'，因为有 {products_using_supplier} 个产品正在使用此供应商"
            )

        # 删除供应商
        db.delete(supplier)
        db.commit()

        return {"message": f"供应商 '{supplier.name}' (ID: {supplier_id}) 已成功删除"}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除供应商失败: {str(e)}")