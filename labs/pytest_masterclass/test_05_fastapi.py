import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field


class TicketInput(BaseModel):
    title: str = Field(min_length=3)


def current_role():
    raise HTTPException(401, "Authentication required")


def create_app():
    app = FastAPI()

    @app.get("/tickets/{ticket_id}")
    def get_ticket(ticket_id: int, role: str = Depends(current_role)):
        if role not in ("viewer", "editor"):
            raise HTTPException(403, "Forbidden")
        if ticket_id != 101:
            raise HTTPException(404, "Not found")
        return {"id": 101, "title": "Server down"}

    @app.post("/tickets", status_code=201)
    def create_ticket(body: TicketInput, role: str = Depends(current_role)):
        if role != "editor":
            raise HTTPException(403, "Forbidden")
        return {"id": 102, "title": body.title}

    return app


@pytest.fixture
def client():
    app = create_app()
    app.dependency_overrides[current_role] = lambda: "viewer"
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_get_success(client):
    response = client.get("/tickets/101")
    assert response.status_code == 200
    assert response.json() == {"id": 101, "title": "Server down"}


def test_not_found(client):
    assert client.get("/tickets/999").status_code == 404


def test_invalid_path(client):
    assert client.get("/tickets/not-a-number").status_code == 422


def test_viewer_cannot_create(client):
    assert client.post("/tickets", json={"title": "New ticket"}).status_code == 403


def test_missing_identity():
    with TestClient(create_app()) as client:
        assert client.get("/tickets/101").status_code == 401


def test_editor_create():
    app = create_app()
    app.dependency_overrides[current_role] = lambda: "editor"
    with TestClient(app) as client:
        response = client.post("/tickets", json={"title": "New ticket"})
        assert response.status_code == 201
        assert response.json()["title"] == "New ticket"
        assert client.post("/tickets", json={"title": ""}).status_code == 422
