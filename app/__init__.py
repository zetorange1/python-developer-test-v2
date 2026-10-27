from pathlib import Path

from flask import Flask, jsonify
from flask_sock import Sock

from app.config import Config
from app.db import init_db
from app.realtime import TicketEventHub
from app.routes.pages import pages_bp
from app.routes.tickets import tickets_bp
from app.routes.realtime import register_websocket_routes


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    if not app.config.get("DATABASE"):
        app.config["DATABASE"] = str(Path(app.instance_path) / "supportdesk.sqlite3")

    init_db(app)

    app.extensions["ticket_event_hub"] = TicketEventHub()
    app.register_blueprint(pages_bp)
    app.register_blueprint(tickets_bp, url_prefix="/api/tickets")

    sock = Sock(app)
    register_websocket_routes(sock, app)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Not found"}), 404

    return app
