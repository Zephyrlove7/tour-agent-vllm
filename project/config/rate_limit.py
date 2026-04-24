"""
基础API限流模块
提供基于IP的简单令牌桶限流
"""

from fastapi import Request, HTTPException
from typing import Dict, Tuple
import time
import logging
from config.settings import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """简单令牌桶限流器"""

    def __init__(self):
        # 存储每个IP的令牌桶状态: (tokens, last_update)
        self.buckets: Dict[str, Tuple[float, float]] = {}
        # 配置
        self.enabled = settings.rate_limit_enabled
        self.max_tokens = settings.rate_limit_requests  # 容量
        self.refill_rate = settings.rate_limit_requests / settings.rate_limit_period  # 令牌/秒

    def _get_ip(self, request: Request) -> str:
        """获取客户端IP"""
        # 优先使用X-Forwarded-For，否则使用客户端地址
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # 取第一个IP
            ip = forwarded.split(",")[0].strip()
        else:
            ip = request.client.host or "unknown"
        return ip

    def _refill_tokens(self, ip: str, now: float) -> float:
        """补充令牌并返回当前令牌数"""
        if ip not in self.buckets:
            # 初始化桶
            self.buckets[ip] = (self.max_tokens, now)
            return self.max_tokens

        tokens, last_update = self.buckets[ip]

        # 计算应补充的令牌
        elapsed = now - last_update
        new_tokens = tokens + elapsed * self.refill_rate

        # 不能超过最大容量
        tokens = min(new_tokens, self.max_tokens)

        # 更新状态
        self.buckets[ip] = (tokens, now)
        return tokens

    def is_allowed(self, request: Request) -> bool:
        """检查请求是否允许"""
        if not self.enabled:
            return True

        ip = self._get_ip(request)
        now = time.time()

        tokens = self._refill_tokens(ip, now)

        if tokens >= 1:
            # 消耗一个令牌
            self.buckets[ip] = (tokens - 1, now)
            return True
        else:
            logger.warning(f"限流触发: IP={ip}, 路径={request.url.path}")
            return False

    def get_remaining(self, request: Request) -> int:
        """获取剩余令牌数"""
        if not self.enabled:
            return self.max_tokens

        ip = self._get_ip(request)
        now = time.time()

        if ip not in self.buckets:
            return self.max_tokens

        tokens = self._refill_tokens(ip, now)
        return int(tokens)


async def rate_limit_middleware(request: Request, call_next):
    """限流中间件"""
    limiter = RateLimiter()

    if not limiter.is_allowed(request):
        raise HTTPException(
            status_code=429,
            detail={
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": "请求过于频繁，请稍后再试",
                    "details": f"限流配置: {settings.rate_limit_requests}次/{settings.rate_limit_period}秒"
                }
            }
        )

    # 添加剩余请求头
    response = await call_next(request)
    remaining = limiter.get_remaining(request)
    response.headers["X-RateLimit-Remaining"] = str(remaining)
    response.headers["X-RateLimit-Limit"] = str(settings.rate_limit_requests)
    response.headers["X-RateLimit-Period"] = str(settings.rate_limit_period)

    return response


# 全局限流器实例
rate_limiter = RateLimiter()