"""
API认证模块
提供简单的API密钥认证中间件
"""

from fastapi import Request, HTTPException, status
from fastapi.security import APIKeyHeader
from typing import Optional, List
import logging

from config.settings import settings

logger = logging.getLogger(__name__)

# API密钥头部名称
API_KEY_HEADER = "X-API-Key"

# 创建API密钥头部安全方案
api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


class APIAuthMiddleware:
    """API认证中间件"""

    def __init__(self):
        # 公开路径（无需认证）
        self.public_paths = [
            "/",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/health",
            "/agents",  # 智能体列表通常公开
            "/api/cities",  # 城市列表通常公开
        ]

        # 获取配置的API密钥
        self.valid_api_key = settings.api_key.get_secret_value()


    def is_public_path(self, path: str) -> bool:
        """检查是否为公开路径"""
        # 精确匹配
        if path in self.public_paths:
            return True

        # 前缀匹配（例如/docs下的所有路径）
        for public_path in self.public_paths:
            if path.startswith(public_path + "/"):
                return True

        return False

    async def __call__(self, request: Request, call_next):
        """
        认证中间件处理（已禁用，直接传递请求）
        """
        # 安全功能已禁用，直接传递请求
        return await call_next(request)


# 全局中间件实例
auth_middleware = APIAuthMiddleware()


def require_api_key():
    """依赖注入函数，用于需要API密钥的端点"""
    async def dependency(request: Request):
        # 这里可以添加更复杂的权限检查
        # 目前由中间件统一处理
        pass
    return dependency