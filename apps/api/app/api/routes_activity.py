import json
from queue import Queue

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.services.activity import activity_broker

router = APIRouter(prefix="/api/activity", tags=["activity"])


@router.get("/{agent_id}")
def recent_activity(agent_id: str, limit: int = 50) -> list[dict]:
    return [event.model_dump() for event in activity_broker.recent(agent_id, limit=limit)]


@router.get("/{agent_id}/stream")
def stream_activity(agent_id: str):
    queue: Queue = activity_broker.subscribe(agent_id)

    def event_stream():
        try:
            while True:
                event = activity_broker.poll(queue, timeout=1.0)
                if event is None:
                    yield ": heartbeat\n\n"
                    continue
                data = json.dumps(event.model_dump(), default=str)
                yield f"data: {data}\n\n"
        finally:
            activity_broker.unsubscribe(agent_id, queue)

    return StreamingResponse(event_stream(), media_type="text/event-stream")
