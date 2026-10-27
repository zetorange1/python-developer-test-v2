def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_default_ticket_pagination(client):
    response = client.get("/api/tickets")
    assert response.status_code == 200
    assert len(response.json["items"]) == 10
    assert response.json["pagination"] == {"page": 1, "per_page": 10, "total": 18, "pages": 2}


def test_filters_combine(client):
    response = client.get("/api/tickets?status=open&priority=high&per_page=50")
    assert response.status_code == 200
    assert all(row["status"] == "open" and row["priority"] == "high" for row in response.json["items"])


def test_invalid_query_parameters(client):
    for query in ("page=0", "per_page=51", "status=unknown", "priority=critical"):
        response = client.get(f"/api/tickets?{query}")
        assert response.status_code == 400


def test_detail_and_status_update(client):
    response = client.get("/api/tickets/1")
    assert response.status_code == 200
    response = client.patch("/api/tickets/1/status", json={"status": "resolved"})
    assert response.status_code == 200
    assert response.json["status"] == "resolved"


def test_create_ticket(client):
    response = client.post("/api/tickets", json={"title": "New request", "priority": "high"})
    assert response.status_code == 201
    assert response.json["title"] == "New request"
    assert response.json["status"] == "open"


def test_ticket_stats_include_all_statuses(client):
    response = client.get("/api/tickets/stats")
    assert response.status_code == 200
    assert set(response.json) == {"open", "in_progress", "resolved", "closed"}
    assert sum(response.json.values()) == 18
