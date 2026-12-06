"""Petit pub/sub en mémoire pour pousser les events de tâches aux connexions SSE ouvertes."""

import asyncio
import itertools

_subscribers: dict[str, list[asyncio.Queue]] = {}
_next_id = itertools.count(1)


def subscribe(user_id: str) -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue()
    _subscribers.setdefault(user_id, []).append(queue)
    return queue


def unsubscribe(user_id: str, queue: asyncio.Queue) -> None:
    queues = _subscribers.get(user_id, [])

    if queue in queues:
        queues.remove(queue)

    if not queues:
        _subscribers.pop(user_id, None)


def publish(user_id: str, event_type: str, data: dict) -> None:
    queues = _subscribers.get(user_id, [])

    if not queues:
        return

    event = {"id": next(_next_id), "type": event_type, "data": data}

    for queue in queues:
        queue.put_nowait(event)
