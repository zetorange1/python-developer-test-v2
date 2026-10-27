from flask import current_app


def register_websocket_routes(sock, app):
    @sock.route("/ws/tickets")
    def tickets_websocket(ws):
        hub = app.extensions["ticket_event_hub"]
        hub.connect(ws)
        try:
            while True:
                message = ws.receive()
                if message is None:
                    break
                if message == "ping":
                    ws.send('{"type":"pong"}')
        except Exception as exc:
            app.logger.debug("Ticket WebSocket ended: %s", exc)
        finally:
            hub.disconnect(ws)
