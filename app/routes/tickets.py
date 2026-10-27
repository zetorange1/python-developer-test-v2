from flask import Blueprint, current_app, jsonify, request

from app.services import ticket_service
from app.services.ticket_service import ValidationError

tickets_bp = Blueprint("tickets", __name__)


def publish_ticket_event(action, ticket):
    current_app.extensions["ticket_event_hub"].publish({
        "type": "ticket_changed",
        "action": action,
        "ticket": {"id": ticket["id"], "title": ticket["title"], "status": ticket["status"], "priority": ticket["priority"]},
    })


@tickets_bp.get("")
def list_tickets():
    try:
        result = ticket_service.list_tickets(request.args)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(result)


@tickets_bp.get("/stats")
def ticket_stats():
    return jsonify(ticket_service.ticket_status_counts())


@tickets_bp.get("/<int:ticket_id>")
def ticket_detail(ticket_id):
    ticket = ticket_service.get_ticket(ticket_id)
    if ticket is None:
        return jsonify({"error": "Ticket not found"}), 404
    return jsonify(ticket)


@tickets_bp.post("")
def create_ticket():
    payload = request.get_json(silent=True) or {}
    try:
        ticket = ticket_service.create_ticket(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    publish_ticket_event("created", ticket)
    return jsonify(ticket), 201


@tickets_bp.patch("/<int:ticket_id>/status")
def change_ticket_status(ticket_id):
    payload = request.get_json(silent=True) or {}
    try:
        ticket = ticket_service.change_status(ticket_id, payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    if ticket is None:
        return jsonify({"error": "Ticket not found"}), 404
    publish_ticket_event("status_updated", ticket)
    return jsonify(ticket)
