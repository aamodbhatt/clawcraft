from collections import defaultdict
from threading import Lock
from time import time

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings


class RateLimiter:
    def __init__(self, per_minute: int = 30) -> None:
        self.limit = per_minute
        self.settings = get_settings()
        self._redis: Redis | None = None
        self._memory: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

        try:
            self._redis = Redis.from_url(self.settings.redis_url, decode_responses=True)
            self._redis.ping()
        except RedisError:
            self._redis = None

    def allow(self, key: str) -> bool:
        now = int(time())
        bucket = now // 60
        redis_key = f"ratelimit:{key}:{bucket}"

        if self._redis:
            count = self._redis.incr(redis_key)
            if count == 1:
                self._redis.expire(redis_key, 75)
            return count <= self.limit

        with self._lock:
            self._memory[key] = [t for t in self._memory[key] if now - t < 60]
            self._memory[key].append(now)
            return len(self._memory[key]) <= self.limit


rate_limiter = RateLimiter(per_minute=20)
