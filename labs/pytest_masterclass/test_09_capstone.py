from typing import Literal
from unittest.mock import Mock
import httpx
import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Ticket(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    id: int
    title: str


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    priority: Literal["low", "high"]


class TriageInput(BaseModel):
    ticket_id: int = Field(gt=0, strict=True)


class CRMAdapter:
    def __init__(self, client):
        self.client = client

    def fetch(self, tenant, ticket_id):
        response = self.client.get(f"/cases/{ticket_id}", params={"tenant": tenant})
        response.raise_for_status()
        raw = response.json()
        ticket = Ticket.model_validate({"id": raw["case_id"], "title": raw["subject"]})
        if ticket.id != ticket_id or raw["tenant"] != tenant:
            raise ValueError("resource identity mismatch")
        return ticket


def create_app(source, model):
    app = FastAPI()

    @app.post("/triage")
    def triage(data: TriageInput, x_demo_token: str | None = Header(None)):
        # Synthetic fixture identity, NOT production authentication.
        tenant = {"demo-a": "a", "demo-b": "b"}.get(x_demo_token)
        if tenant is None:
            raise HTTPException(401, "Authentication required")
        try:
            ticket = source.fetch(tenant, data.ticket_id)
        except httpx.HTTPStatusError as error:
            if error.response.status_code == 404:
                raise HTTPException(404, "Ticket not found")
            raise HTTPException(502, "CRM unavailable")
        except (httpx.RequestError, ValueError, KeyError, TypeError):
            raise HTTPException(502, "Invalid CRM response")
        decision = {"status": "review_required", "priority": None}
        try:
            proposal = Proposal.model_validate(model.propose(ticket))
        except (TimeoutError, ValidationError):
            return decision
        if proposal.priority == "low":
            return {"status": "suggested", "priority": "low"}
        return decision

    return app


@pytest.fixture
def system():
    def upstream(request):
        tenant = request.url.params["tenant"]
        ticket_id = int(request.url.path.rsplit("/", 1)[-1])
        if ticket_id == 500:
            return httpx.Response(503)
        if ticket_id == 999 or tenant != "a":
            return httpx.Response(404)
        if ticket_id == 777:
            return httpx.Response(200, json={
                "case_id": 999, "subject": "Wrong ticket", "tenant": tenant})
        return httpx.Response(200, json={
            "case_id": ticket_id, "subject": "Profile update", "tenant": tenant})

    model = Mock()
    model.propose.return_value = {"priority": "low"}
    with httpx.Client(base_url="https://crm.example.test",
                      transport=httpx.MockTransport(upstream), timeout=2.0) as http:
        with TestClient(create_app(CRMAdapter(http), model)) as client:
            yield client, model


def test_safe_suggestion(system):
    client, model = system
    response = client.post("/triage", json={"ticket_id": 101},
                           headers={"X-Demo-Token": "demo-a"})
    assert response.status_code == 200
    assert response.json() == {"status": "suggested", "priority": "low"}
    model.propose.assert_called_once_with(Ticket(id=101, title="Profile update"))


@pytest.mark.parametrize("proposal", [
    {"priority": "high"}, {"priority": "unknown"}, {"priority": "low", "extra": True}
])
def test_review_required(system, proposal):
    client, model = system
    model.propose.return_value = proposal
    response = client.post("/triage", json={"ticket_id": 101},
                           headers={"X-Demo-Token": "demo-a"})
    assert response.status_code == 200
    assert response.json() == {"status": "review_required", "priority": None}


def test_model_timeout(system):
    client, model = system
    model.propose.side_effect = TimeoutError("synthetic timeout")
    response = client.post("/triage", json={"ticket_id": 101},
                           headers={"X-Demo-Token": "demo-a"})
    assert response.status_code == 200
    assert response.json() == {"status": "review_required", "priority": None}


@pytest.mark.parametrize("ticket_id,token,status", [
    (999, "demo-a", 404), (500, "demo-a", 502), (777, "demo-a", 502),
    (101, "demo-b", 404), (0, "demo-a", 422),
    ("101", "demo-a", 422), (101, None, 401)
])
def test_rejected_before_model(system, ticket_id, token, status):
    client, model = system
    headers = {"X-Demo-Token": token} if token else {}
    response = client.post("/triage", json={"ticket_id": ticket_id}, headers=headers)
    assert response.status_code == status
    model.propose.assert_not_called()
