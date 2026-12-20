import pytest
import main

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.database import get_db

@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False}
    )
    TestingSessionLocal = sessionmaker(bind=engine)
    def override_get_db():
        with TestingSessionLocal() as db:
            yield db
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", TestingSessionLocal)
    monkeypatch.setitem(
        main.app.dependency_overrides,
        get_db,
        override_get_db
    )
    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        engine.dispose()

def create_client(client):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })
    assert response.status_code == 201
    return response.json()["id"]

def test_duplicate_client(client):
    create_client(client)
    response = client.post("/clients", json={
        "name": "Пётр",
        "phone": "+79991234567"
    })
    assert response.status_code == 409

def test_visit_limit(client):
    client_id = create_client(client)
    response = client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 1}
    )
    assert response.status_code == 201
    response = client.post(
        f"/clients/{client_id}/visits"
    )
    assert response.status_code == 201
    assert response.json()["visit_left"] == 0
    response = client.post(
        f"/clients/{client_id}/visits"
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Нет активного абонемента"

def test_unlimited_membership(client):
    client_id = create_client(client)
    response = client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 3}
    )
    assert response.status_code == 201
    for _ in range(3):
        response = client.post(
            f"/clients/{client_id}/visits"
        )
        assert response.status_code == 201
        assert response.json()["visit_left"] is None

def test_second_membership(client):
    client_id = create_client(client)
    response = client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 2}
    )
    assert response.status_code == 201
    response = client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 3}
    )
    assert response.status_code == 409

def test_get_plans(client):
    response = client.get("/plans")
    assert response.status_code == 200
    assert len(response.json()) == 3

def test_client_not_found(client):
    response = client.get("/clients/999")
    assert response.status_code == 404