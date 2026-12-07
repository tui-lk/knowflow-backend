"""日志配置 + 请求日志中间件。"""

import logging
import time

from fastapi import Request

logger = logging.getLogger("knowflow.request")


def setup_logging():
    """配置根日志：INFO 级别，一行一条，带时间/级别/来源。"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )


async def log_requests(request: Request, call_next):
    """每个请求记一行：方法 路径 -> 状态码 | 耗时。"""
    start = time.perf_counter()
    status_code = 500          # 先按最坏情况记；成功时被下面覆盖
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        cost_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "%s %s -> %d | %.1f ms",
            request.method, request.url.path, status_code, cost_ms,
        )