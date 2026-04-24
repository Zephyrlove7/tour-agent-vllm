"""
性能监控模块
记录请求处理时间和基本指标
"""

import time
from fastapi import Request
import logging
from typing import Dict, Any
from collections import defaultdict

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """性能监控器"""

    def __init__(self):
        # 请求计数器
        self.request_count = defaultdict(int)
        # 响应时间统计
        self.response_times = []
        # 最大记录数
        self.max_records = 1000

    def record_request(self, path: str, method: str, duration: float):
        """记录请求"""
        # 递增计数器
        key = f"{method} {path}"
        self.request_count[key] += 1

        # 记录响应时间
        self.response_times.append((path, method, duration))
        if len(self.response_times) > self.max_records:
            self.response_times.pop(0)

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_requests = sum(self.request_count.values())

        if not self.response_times:
            return {
                "total_requests": total_requests,
                "endpoint_counts": dict(self.request_count),
                "avg_response_time": 0,
                "p95_response_time": 0
            }

        # 计算平均响应时间
        times = [rt[2] for rt in self.response_times]
        avg_time = sum(times) / len(times)

        # 计算P95响应时间
        sorted_times = sorted(times)
        p95_index = int(len(sorted_times) * 0.95)
        p95_time = sorted_times[p95_index] if p95_index < len(sorted_times) else sorted_times[-1]

        return {
            "total_requests": total_requests,
            "endpoint_counts": dict(self.request_count),
            "avg_response_time": avg_time,
            "p95_response_time": p95_time,
            "sample_size": len(self.response_times)
        }


# 全局监控器实例
monitor = PerformanceMonitor()


async def monitoring_middleware(request: Request, call_next):
    """监控中间件 - 记录请求处理时间"""
    start_time = time.time()

    try:
        response = await call_next(request)
        return response
    finally:
        # 计算处理时间
        duration = time.time() - start_time

        # 记录请求
        monitor.record_request(
            path=request.url.path,
            method=request.method,
            duration=duration
        )

        # 慢请求日志（>2秒）
        if duration > 2.0:
            logger.warning(
                f"慢请求: {request.method} {request.url.path} "
                f"耗时: {duration:.2f}s"
            )
        elif duration > 1.0:
            logger.info(
                f"请求处理: {request.method} {request.url.path} "
                f"耗时: {duration:.2f}s"
            )


def get_monitoring_stats():
    """获取监控统计"""
    return monitor.get_stats()