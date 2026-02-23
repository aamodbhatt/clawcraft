from collections import defaultdict, deque
from datetime import datetime
from queue import Empty, Queue
from threading import Lock

from app.schemas.activity import ActivityEvent


class ActivityBroker:
    def __init__(self) -> None:
        self._events: dict[str, deque[ActivityEvent]] = defaultdict(lambda: deque(maxlen=200))
        self._subscribers: dict[str, list[Queue]] = defaultdict(list)
        self._lock = Lock()

    def publish(self, agent_id: str, topic: str, message: str, payload: dict | None = None, level: str = "info") -> None:
        event = ActivityEvent(
            topic=topic,
            message=message,
            level=level,
            payload=payload or {},
            created_at=datetime.utcnow(),
        )
        with self._lock:
            self._events[agent_id].append(event)
            for subscriber in self._subscribers[agent_id]:
                subscriber.put(event)

    def recent(self, agent_id: str, limit: int = 50) -> list[ActivityEvent]:
        with self._lock:
            return list(self._events[agent_id])[-limit:]

    def subscribe(self, agent_id: str) -> Queue:
        queue: Queue = Queue(maxsize=100)
        with self._lock:
            self._subscribers[agent_id].append(queue)
        return queue

    def unsubscribe(self, agent_id: str, queue: Queue) -> None:
        with self._lock:
            if queue in self._subscribers[agent_id]:
                self._subscribers[agent_id].remove(queue)

    @staticmethod
    def poll(queue: Queue, timeout: float = 1.0):
        try:
            return queue.get(timeout=timeout)
        except Empty:
            return None


activity_broker = ActivityBroker()
