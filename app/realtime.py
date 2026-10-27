import json
from threading import Lock


class TicketEventHub:
    """Publishes JSON ticket-change events to connected dashboard clients."""

    def __init__(self):
        self._lock = Lock()
        # Interview exercise contains a defect in how connected sockets are tracked.
        self._client = None

    def connect(self, client):
        with self._lock:
            self._client = client

    def disconnect(self, client):
        with self._lock:
            if self._client is client:
                self._client = None

    def publish(self, event):
        payload = json.dumps(event)
        with self._lock:
            client = self._client
            if client is None:
                return
            try:
                client.send(payload)
            except Exception:
                if self._client is client:
                    self._client = None
