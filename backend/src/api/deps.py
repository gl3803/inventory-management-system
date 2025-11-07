"""
API依赖项

提供FastAPI路由的依赖项注入功能。
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Generator

from ..models.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话依赖项

    Yields:
        Session: 数据库会话对象
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库连接错误"
        )
    finally:
        db.close()


def validate_page_size(page: int = 1, size: int = 20) -> tuple[int, int]:
    """
    验证分页参数

    Args:
        page: 页码
        size: 每页数量

    Returns:
        tuple[int, int]: 验证后的页码和每页数量
    """
    if page < 1:
        page = 1
    if size < 1:
        size = 20
    elif size > 100:
        size = 100

    return page, size