import json

import redis.asyncio as redis

from app.core.config import settings

CACHE_EXPIRE = 60

redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
)


async def get_cache(key: str):
    data = await redis_client.get(key)

    if data is None:
        return None

    return json.loads(data)


async def set_cache(
    key: str,
    value,
    expire: int = CACHE_EXPIRE,
):
    await redis_client.set(
        key,
        json.dumps(value),
        ex=expire,
    )


async def delete_cache(key: str):
    await redis_client.delete(key)


async def delete_cache_pattern(pattern: str):
    keys = []
    async for key in redis_client.scan_iter(match=pattern):
        keys.append(key)
    if keys:
        await redis_client.delete(*keys)