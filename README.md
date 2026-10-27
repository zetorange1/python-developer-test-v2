# SupportDesk — Senior Python Interview Starter

A medium-sized Flask project for a customer-support ticket queue. It includes a layered API, SQLite persistence, a working dashboard with ticket filters and pagination, and live ticket notifications over WebSockets.

## Requirements

- Python 3.10+
- pip
- No external database or API account required

## Run locally

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

### macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py
```

The app creates and seeds `instance/supportdesk.sqlite3` automatically on first run. It uses `debug=True` with the reloader disabled, so it will not automatically restart when source files change.

## Tests

Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

macOS / Linux:

```bash
.venv/bin/python -m pytest -q
```

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/tickets` | Filter and paginate ticket list |
| GET | `/api/tickets/stats` | Global ticket counts by status |
| GET | `/api/tickets/1` | Ticket details |
| POST | `/api/tickets` | Create a ticket |
| PATCH | `/api/tickets/1/status` | Update ticket status |
| WebSocket | `/ws/tickets` | Receive real-time ticket-change events |

## WebSocket event format

The browser connects to `/ws/tickets`. Ticket creation and status changes publish a JSON message similar to:

```json
{
  "type": "ticket_changed",
  "action": "status_updated",
  "ticket": { "id": 3, "status": "resolved" }
}
```

Connected dashboards use these events to refresh the ticket list without requiring a manual page reload.

## Project structure

```text
app/
  __init__.py
  config.py
  db.py
  realtime.py
  repositories/ticket_repository.py
  routes/pages.py
  routes/tickets.py
  routes/realtime.py
  services/ticket_service.py
  static/app.css
  static/app.js
  templates/index.html
run.py
requirements.txt
tests/
```

See `INTERVIEW_TASK.txt` for the candidate task. Keep `INTERVIEWER_GUIDE.md` separate from the candidate handoff.
