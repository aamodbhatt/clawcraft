from collections import defaultdict, deque
from threading import Lock

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings


class TaskQueueService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._redis: Redis | None = None
        self._memory: dict[str, deque[str]] = defaultdict(deque)
        self._lock = Lock()

        try:
            self._redis = Redis.from_url(self.settings.redis_url, decode_responses=True)
            self._redis.ping()
        except RedisError:
            self._redis = None

    def enqueue(self, agent_id: str, run_id: str) -> None:
        key = f"queue:{agent_id}"
        if self._redis:
            self._redis.rpush(key, run_id)
            return
        with self._lock:
            self._memory[key].append(run_id)

    def dequeue(self, agent_id: str, run_id: str) -> None:
        key = f"queue:{agent_id}"
        if self._redis:
            self._redis.lrem(key, 1, run_id)
            return
        with self._lock:
            if run_id in self._memory[key]:
                self._memory[key].remove(run_id)

    def depth(self, agent_id: str) -> int:
        key = f"queue:{agent_id}"
        if self._redis:
            return int(self._redis.llen(key))
        with self._lock:
            return len(self._memory[key])


task_queue_service = TaskQueueService()
