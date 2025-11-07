"""
产品相关的Pydantic模式

定义API请求和响应的数据验证模式。
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class ProductBase(BaseModel):
    """产品基础模式"""
    product_code: str = Field(..., min_length=1, max_length=50, description="产品编号，必须唯一")
    name: str = Field(..., min_length=1, max_length=200, description="产品名称")
    description: Optional[str] = Field(None, description="产品描述")
    category_id: Optional[int] = Field(None, description="分类ID")
    supplier_id: Optional[int] = Field(None, description="供应商ID")
    purchase_price: Decimal = Field(..., ge=0, description="进货价，必须≥0")
    suggested_retail_price: Decimal = Field(..., ge=0, description="建议售价，必须≥0")
    current_stock: int = Field(0, ge=0, description="当前库存，必须≥0")
    minimum_stock: int = Field(10, ge=0, description="最低库存，必须≥0")
    location: Optional[str] = Field(None, max_length=100, description="存储位置")
    notes: Optional[str] = Field(None, description="备注")

    @validator('suggested_retail_price')
    def validate_retail_price(cls, v, values):
        """验证建议售价不小于进货价"""
        if 'purchase_price' in values and v < values['purchase_price']:
            raise ValueError('建议售价不能小于进货价')
        return v


class ProductCreate(ProductBase):
    """创建产品模式"""
    pass


class ProductUpdate(BaseModel):
    """更新产品模式"""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="产品名称")
    description: Optional[str] = Field(None, description="产品描述")
    category_id: Optional[int] = Field(None, description="分类ID")
    supplier_id: Optional[int] = Field(None, description="供应商ID")
    purchase_price: Optional[Decimal] = Field(None, ge=0, description="进货价，必须≥0")
    suggested_retail_price: Optional[Decimal] = Field(None, ge=0, description="建议售价，必须≥0")
    current_stock: Optional[int] = Field(None, ge=0, description="当前库存，必须≥0")
    minimum_stock: Optional[int] = Field(None, ge=0, description="最低库存，必须≥0")
    location: Optional[str] = Field(None, max_length=100, description="存储位置")
    notes: Optional[str] = Field(None, description="备注")

    @validator('suggested_retail_price')
    def validate_retail_price(cls, v, values):
        """验证建议售价不小于进货价"""
        if v is not None and 'purchase_price' in values and values['purchase_price'] is not None:
            if v < values['purchase_price']:
                raise ValueError('建议售价不能小于进货价')
        return v


class ProductInDB(ProductBase):
    """数据库中的产品模式"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductResponse(ProductInDB):
    """产品响应模式"""
    stock_status: str = Field(..., description="库存状态")
    total_value: float = Field(..., description="库存总价值")
    category: Optional[dict] = Field(None, description="分类信息")
    supplier: Optional[dict] = Field(None, description="供应商信息")


class ProductList(BaseModel):
    """产品列表响应模式"""
    items: List[ProductResponse] = Field(..., description="产品列表")
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    size: int = Field(..., description="每页数量")
    pages: int = Field(..., description="总页数")


class ProductSearch(BaseModel):
    """产品搜索模式"""
    q: str = Field(..., description="搜索查询")
    fields: Optional[List[str]] = Field(None, description="搜索字段")
    limit: int = Field(50, ge=1, le=200, description="结果数量限制")


class ProductSearchResponse(BaseModel):
    """产品搜索响应模式"""
    results: List[ProductResponse] = Field(..., description="搜索结果")
    total: int = Field(..., description="搜索结果总数")