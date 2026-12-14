"""基于 Redis 的固定窗口限流。"""

import logging
import time

from fastapi import Depends, HTTPException
from redis.exceptions import RedisError

from core.cache import get_redis
from core.deps import get_current_user

logger = logging.getLogger("knowflow.limiter")


def hit_limit(user: str, name: str, limit: int, window_seconds: int) -> bool:
    """固定窗口计数：同一 user 在 window 内超过 limit 次返回 True。

    用 INCR 而不是 GET+SET：INCR 是原子操作，并发下不会算错。
    Redis 不可用时 fail-open（放行），不让限流器自身拖垮服务。
    """
    bucket = int(time.time() // window_seconds)
    key = f"rl:{name}:{user}:{bucket}"
    try:
        client = get_redis()
        current = client.incr(key)
        if current == 1:
            client.expire(key, window_seconds)
        return current > limit
    except RedisError:
        logger.warning("Redis 限流失败，放行: %s", key)
        return False


def rate_limit(name: str, limit: int, window_seconds: int = 60):
    """依赖工厂：给路由加限流，超限抛 429。"""

    def dependency(username: str = Depends(get_current_user)) -> None:
        if hit_limit(username, name, limit, window_seconds):
            raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")

    return dependency
