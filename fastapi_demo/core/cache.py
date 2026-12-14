"""Redis 客户端与缓存助手（同步客户端，调用方在异步路由里用 run_in_threadpool 包住）。"""

import logging

import redis
from redis.exceptions import RedisError

from core.config import REDIS_URL

logger = logging.getLogger("knowflow.cache")

_client = None


def get_redis() -> redis.Redis:
    """懒加载单例；连不上时抛 RedisError，由调用方决定降级策略。"""
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
    return _client


def cache_get(key: str) -> str | None:
    """读缓存；Redis 不可用时降级为未命中（fail-open）。"""
    try:
        return get_redis().get(key)
    except RedisError:
        logger.warning("Redis 读缓存失败，降级为未命中: %s", key)
        return None


def cache_set(key: str, value: str, ttl_seconds: int) -> None:
    """写缓存；Redis 不可用时静默跳过（fail-open）。"""
    try:
        get_redis().set(key, value, ex=ttl_seconds)
    except RedisError:
        logger.warning("Redis 写缓存失败，跳过: %s", key)
