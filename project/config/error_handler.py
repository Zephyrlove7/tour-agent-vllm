"""
统一错误处理模块
提供标准化的错误响应格式和异常处理中间件
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import traceback
from datetime import datetime

logger = logging.getLogger(__name__)


# ==================== 错误响应模型 ====================
class ErrorDetail(BaseModel):
    """错误详情"""
    code: str  # 错误代码，如 "API_KEY_INVALID", "VALIDATION_ERROR"
    message: str  # 用户友好的错误消息
    details: Optional[str] = None  # 调试详情（生产环境可隐藏）


class ErrorResponse(BaseModel):
    """统一错误响应格式"""
    success: bool = False
    error: ErrorDetail
    timestamp: str


# ==================== 自定义异常类 ====================
class APIException(Exception):
    """基础API异常"""
    def __init__(self, code: str, message: str, details: Optional[str] = None, status_code: int = 500):
        self.code = code
        self.message = message
        self.details = details
        self.status_code = status_code
        super().__init__(self.message)


class ValidationException(APIException):
    """输入验证异常"""
    def __init__(self, message: str = "输入参数验证失败", details: Optional[str] = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            details=details,
            status_code=400
        )


class AuthenticationException(APIException):
    """认证异常"""
    def __init__(self, message: str = "认证失败", details: Optional[str] = None):
        super().__init__(
            code="AUTHENTICATION_ERROR",
            message=message,
            details=details,
            status_code=401
        )


class AuthorizationException(APIException):
    """授权异常"""
    def __init__(self, message: str = "权限不足", details: Optional[str] = None):
        super().__init__(
            code="AUTHORIZATION_ERROR",
            message=message,
            details=details,
            status_code=403
        )


class ResourceNotFoundException(APIException):
    """资源未找到异常"""
    def __init__(self, message: str = "请求的资源不存在", details: Optional[str] = None):
        super().__init__(
            code="RESOURCE_NOT_FOUND",
            message=message,
            details=details,
            status_code=404
        )


class RateLimitException(APIException):
    """限流异常"""
    def __init__(self, message: str = "请求过于频繁", details: Optional[str] = None):
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message=message,
            details=details,
            status_code=429
        )


class ExternalServiceException(APIException):
    """外部服务异常"""
    def __init__(self, service_name: str, message: Optional[str] = None, details: Optional[str] = None):
        super().__init__(
            code=f"EXTERNAL_SERVICE_ERROR_{service_name.upper()}",
            message=message or f"{service_name}服务暂时不可用",
            details=details,
            status_code=503
        )


class DatabaseException(APIException):
    """数据库异常"""
    def __init__(self, message: str = "数据库操作失败", details: Optional[str] = None):
        super().__init__(
            code="DATABASE_ERROR",
            message=message,
            details=details,
            status_code=500
        )


# ==================== 错误处理器 ====================
def create_error_response(
    code: str,
    message: str,
    details: Optional[str] = None,
    status_code: int = 500
) -> JSONResponse:
    """创建统一错误响应"""
    error_detail = ErrorDetail(code=code, message=message, details=details)
    error_response = ErrorResponse(
        error=error_detail,
        timestamp=datetime.now().isoformat()
    )

    return JSONResponse(
        status_code=status_code,
        content=error_response.model_dump()
    )


async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    # 记录异常详情
    error_traceback = traceback.format_exc()
    logger.error(f"未处理的异常: {exc}\n{error_traceback}")

    # 根据异常类型返回相应的错误响应
    if isinstance(exc, HTTPException):
        # FastAPI的HTTPException
        return create_error_response(
            code="HTTP_ERROR",
            message=exc.detail,
            status_code=exc.status_code
        )

    elif isinstance(exc, RequestValidationError):
        # Pydantic验证错误
        error_details = []
        for error in exc.errors():
            loc = ".".join(str(l) for l in error.get("loc", []))
            msg = error.get("msg", "未知错误")
            error_details.append(f"{loc}: {msg}")

        return create_error_response(
            code="VALIDATION_ERROR",
            message="请求参数验证失败",
            details="; ".join(error_details),
            status_code=422
        )

    elif isinstance(exc, APIException):
        # 自定义API异常
        return create_error_response(
            code=exc.code,
            message=exc.message,
            details=exc.details,
            status_code=exc.status_code
        )

    else:
        # 其他未捕获的异常
        # 生产环境隐藏详细错误信息
        from config.settings import settings
        if settings.is_production:
            details = None
        else:
            details = str(exc)

        return create_error_response(
            code="INTERNAL_SERVER_ERROR",
            message="服务器内部错误",
            details=details,
            status_code=500
        )


# ==================== 中间件 ====================
async def error_handling_middleware(request: Request, call_next):
    """
    错误处理中间件
    捕获未处理的异常并返回统一格式
    """
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        # 交给全局异常处理器处理
        return await global_exception_handler(request, exc)


def setup_exception_handlers(app):
    """设置异常处理器"""
    # 注册全局异常处理器
    app.add_exception_handler(Exception, global_exception_handler)
    app.add_exception_handler(HTTPException, global_exception_handler)
    app.add_exception_handler(RequestValidationError, global_exception_handler)
    app.add_exception_handler(APIException, global_exception_handler)

    logger.info("统一错误处理中间件已加载")
    return app


# 全局中间件实例
error_handler = error_handling_middleware