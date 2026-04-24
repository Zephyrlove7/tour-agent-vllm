"""
安全配置模块
提供安全头部中间件和其他安全相关功能
"""

from fastapi import Request
from fastapi.responses import Response
import logging
from typing import Optional

from config.settings import settings

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware:
    """安全头部中间件"""

    def __init__(self):
        # 安全头部配置（已禁用）
        self.security_headers = {
            # 防止XSS攻击
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",  # 防止点击劫持
            "X-XSS-Protection": "1; mode=block",

            # 内容安全策略（CSP）- 宽松配置，可根据需要收紧
            "Content-Security-Policy": (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' data:; "
                "connect-src 'self' https://api.deepseek.com https://restapi.amap.com https://tsn.baidu.com;"
            ),

            # 推荐的安全头部
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()",

            # HSTS - 仅在生产环境启用
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains" if settings.is_production else None,
        }

        # 清理None值
        self.security_headers = {k: v for k, v in self.security_headers.items() if v is not None}

    async def __call__(self, request: Request, call_next):
        """安全头部中间件（已禁用，直接传递响应）"""
        response = await call_next(request)
        # 安全头部功能已禁用，不添加任何安全头部
        return response


# 全局安全中间件实例
security_middleware = SecurityHeadersMiddleware()


def get_cors_config():
    """获取CORS配置（本地放行版）"""
    return {
        "allow_origins": ["*"],  # 允许所有前端地址访问
        "allow_credentials": False, # 配合上面这个 * 号，这里必须是 False！
        "allow_methods": ["*"],  # 允许所有方法（放行 OPTIONS）
        "allow_headers": ["*"],  # 允许所有请求头
        "expose_headers": ["Content-Range", "X-Content-Range"],
        "max_age": 600,
    }

def validate_origin(origin: str) -> bool:
    """验证请求源是否在允许列表中"""
    allowed_origins = settings.get_allowed_origins()

    # 开发环境下允许所有本地源
    if settings.is_development and origin and ("localhost" in origin or "127.0.0.1" in origin):
        return True

    # 精确匹配
    if origin in allowed_origins:
        return True

    # 通配符匹配（如果配置中包含通配符）
    for allowed in allowed_origins:
        if allowed.endswith("*"):
            # 简单通配符匹配
            if origin.startswith(allowed[:-1]):
                return True

    return False