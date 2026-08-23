"""
AEGIS Hyperion — Async Event Bus
Barramento de eventos desacoplado para comunicação em tempo real entre agentes,
streaming de telemetria e broadcast para interfaces WebSocket/CLI.
"""

import asyncio
import json
from typing import Any, Callable, Dict, List, Set

class EventBus:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EventBus, cls).__new__(cls)
            cls._instance._subscribers = {}
            cls._instance._wildcard_subscribers = set()
            cls._instance._event_history = []
        return cls._instance

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], Any]) -> None:
        if event_type == "*":
            self._wildcard_subscribers.add(callback)
        else:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = set()
            self._subscribers[event_type].add(callback)

    def unsubscribe(self, event_type: str, callback: Callable) -> None:
        if event_type == "*":
            self._wildcard_subscribers.discard(callback)
        elif event_type in self._subscribers:
            self._subscribers[event_type].discard(callback)

    async def emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        event = {
            "type": event_type,
            "data": payload
        }
        self._event_history.append(event)
        if len(self._event_history) > 500:
            self._event_history.pop(0)

        targets = list(self._subscribers.get(event_type, set())) + list(self._wildcard_subscribers)
        for cb in targets:
            try:
                if asyncio.iscoroutinefunction(cb):
                    await cb(event)
                else:
                    cb(event)
            except Exception:
                pass

    def emit_sync(self, event_type: str, payload: Dict[str, Any]) -> None:
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(self.emit(event_type, payload))
            else:
                asyncio.run(self.emit(event_type, payload))
        except Exception:
            pass

bus = EventBus()
