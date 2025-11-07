"""
自定义异常类

定义应用程序特定的异常类型。
"""

from typing import Any, Dict, Optional


class InventoryManagementException(Exception):
    """库存管理系统基础异常类"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        error_code: Optional[str] = None
    ):
        self.message = message
        self.details = details or {}
        self.error_code = error_code
        super().__init__(self.message)


class ValidationError(InventoryManagementException):
    """数据验证异常"""

    def __init__(self, message: str, field: Optional[str] = None):
        details = {"field": field} if field else {}
        super().__init__(message, details, "VALIDATION_ERROR")


class NotFoundError(InventoryManagementException):
    """资源未找到异常"""

    def __init__(self, resource_type: str, resource_id: Any):
        message = f"{resource_type} (ID: {resource_id}) 未找到"
        details = {"resource_type": resource_type, "resource_id": resource_id}
        super().__init__(message, details, "NOT_FOUND")


class DuplicateError(InventoryManagementException):
    """重复资源异常"""

    def __init__(self, resource_type: str, field: str, value: Any):
        message = f"{resource_type} 的 {field} '{value}' 已存在"
        details = {"resource_type": resource_type, "field": field, "value": value}
        super().__init__(message, details, "DUPLICATE_ERROR")


class BusinessRuleError(InventoryManagementException):
    """业务规则违反异常"""

    def __init__(self, message: str, rule_name: Optional[str] = None):
        details = {"rule_name": rule_name} if rule_name else {}
        super().__init__(message, details, "BUSINESS_RULE_ERROR")


class DatabaseError(InventoryManagementException):
    """数据库操作异常"""

    def __init__(self, message: str, operation: Optional[str] = None):
        details = {"operation": operation} if operation else {}
        super().__init__(f"数据库操作失败: {message}", details, "DATABASE_ERROR")


class ExternalServiceError(InventoryManagementException):
    """外部服务异常"""

    def __init__(self, service_name: str, message: str):
        details = {"service_name": service_name}
        super().__init__(f"{service_name} 服务错误: {message}", details, "EXTERNAL_SERVICE_ERROR")