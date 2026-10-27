import json


class FakeSocket:
    def __init__(self):
        self.messages = []

    def send(self, payload):
        self.messages.append(payload)


def test_connected_dashboard_receives_ticket_events(app, client):
    hub = app.extensions["ticket_event_hub"]
    socket = FakeSocket()
    hub.connect(socket)

    response = client.patch("/api/tickets/1/status", json={"status": "resolved"})

    assert response.status_code == 200
    assert len(socket.messages) == 1
    event = json.loads(socket.messages[0])
    assert event["type"] == "ticket_changed"
    assert event["action"] == "status_updated"
    assert event["ticket"]["id"] == 1
    assert event["ticket"]["status"] == "resolved"
