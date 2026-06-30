from __future__ import annotations

import json
import time
from typing import Any

from app.config import settings

try:
    import redis.asyncio as redis
except Exception:  # pragma: no cover - optional dependency fallback
    redis = None


_fallback_store: dict[str, tuple[Any, float | None]] = {}
_redis_client = None


async def _get_redis_client():
    global _redis_client
    if redis is None:
        return None
    if _redis_client is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def _serialize(data: Any) -> str:
    return json.dumps(data, default=str)


def _deserialize(payload: str | None) -> Any:
    if payload is None:
        return None
    try:
        return json.loads(payload)
    except Exception:
        return payload


async def store_memory(key: str, data: Any, ttl_seconds: int | None = None) -> None:
    client = await _get_redis_client()
    payload = _serialize(data)
    if client is not None:
        await client.set(key, payload, ex=ttl_seconds)
        return

    expires_at = time.time() + ttl_seconds if ttl_seconds else None
    _fallback_store[key] = (data, expires_at)


async def retrieve_memory(key: str, default: Any = None) -> Any:
    client = await _get_redis_client()
    if client is not None:
        payload = await client.get(key)
        return _deserialize(payload) if payload is not None else default

    item = _fallback_store.get(key)
    if not item:
        return default
    data, expires_at = item
    if expires_at and expires_at < time.time():
        _fallback_store.pop(key, None)
        return default
    return data


async def delete_memory(key: str) -> None:
    client = await _get_redis_client()
    if client is not None:
        await client.delete(key)
    _fallback_store.pop(key, None)


async def remember_latest_results(slack_user_id: str, results: list[dict], ttl_seconds: int = 3600) -> None:
    await store_memory(f"slack:{slack_user_id}:latest_results", results, ttl_seconds=ttl_seconds)


async def get_latest_results(slack_user_id: str) -> list[dict]:
    results = await retrieve_memory(f"slack:{slack_user_id}:latest_results", default=[])
    return results or []


async def remember_last_query(slack_user_id: str, query: str) -> None:
    await store_memory(f"slack:{slack_user_id}:last_query", query, ttl_seconds=3600)


async def get_last_query(slack_user_id: str) -> str | None:
    result = await retrieve_memory(f"slack:{slack_user_id}:last_query")
    return result if isinstance(result, str) else None
