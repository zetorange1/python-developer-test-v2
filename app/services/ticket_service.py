from app.repositories import ticket_repository

VALID_STATUSES = {"open", "in_progress", "resolved", "closed"}
VALID_PRIORITIES = {"low", "medium", "high", "urgent"}


class ValidationError(ValueError):
    pass


def parse_positive_int(value, name, default):
    if value is None:
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{name} must be a positive integer") from exc
    if parsed < 1:
        raise ValidationError(f"{name} must be a positive integer")
    return parsed


def list_tickets(query):
    status = query.get("status") or None
    priority = query.get("priority") or None
    assignee = (query.get("assignee") or "").strip() or None
    if status and status not in VALID_STATUSES:
        raise ValidationError(f"status must be one of: {', '.join(sorted(VALID_STATUSES))}")
    if priority and priority not in VALID_PRIORITIES:
        raise ValidationError(f"priority must be one of: {', '.join(sorted(VALID_PRIORITIES))}")

    page = parse_positive_int(query.get("page"), "page", 1)
    per_page = parse_positive_int(query.get("per_page"), "per_page", 10)
    if per_page > 50:
        raise ValidationError("per_page cannot exceed 50")

    items, total = ticket_repository.list_tickets(
        status=status,
        priority=priority,
        assignee=assignee,
        limit=per_page,
        offset=(page - 1) * per_page,
    )
    pages = (total + per_page - 1) // per_page if total else 0
    return {"items": items, "pagination": {"page": page, "per_page": per_page, "total": total, "pages": pages}}


def get_ticket(ticket_id):
    return ticket_repository.get_ticket(ticket_id)


def ticket_status_counts():
    return ticket_repository.ticket_status_counts()


def create_ticket(payload):
    if not isinstance(payload, dict):
        raise ValidationError("JSON body must be an object")
    title = payload.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValidationError("title is required")
    description = payload.get("description", "")
    if not isinstance(description, str):
        raise ValidationError("description must be a string")
    priority = payload.get("priority", "medium")
    if priority not in VALID_PRIORITIES:
        raise ValidationError(f"priority must be one of: {', '.join(sorted(VALID_PRIORITIES))}")
    assignee_id = payload.get("assignee_id")
    if assignee_id is not None:
        try:
            assignee_id = int(assignee_id)
        except (TypeError, ValueError) as exc:
            raise ValidationError("assignee_id must be an integer or null") from exc
        from app.db import get_db
        if not get_db().execute("SELECT 1 FROM users WHERE id = ?", (assignee_id,)).fetchone():
            raise ValidationError("assignee_id does not reference an existing user")
    return ticket_repository.create_ticket(title=title.strip(), description=description, priority=priority, assignee_id=assignee_id)


def change_status(ticket_id, payload):
    if not isinstance(payload, dict):
        raise ValidationError("JSON body must be an object")
    status = payload.get("status")
    if status not in VALID_STATUSES:
        raise ValidationError(f"status must be one of: {', '.join(sorted(VALID_STATUSES))}")
    return ticket_repository.update_status(ticket_id, status)
