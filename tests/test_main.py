
from fastapi.testclient import TestClient

from app.main import app, calculate_fee

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_fee_calculation():
    assert calculate_fee(10) == 2
    assert calculate_fee(50) == 2
    assert calculate_fee(66.67) == 2
    assert calculate_fee(100) == 3
    assert calculate_fee(1000) == 30


def test_create_transfer():
    response = client.post("/transfers", json={
        "customerId": 1,
        "recipientId": 1,
        "amount": 100
    })

    assert response.status_code == 201
    assert response.json()["fee"] == "3.00"
    assert response.json()["total"] == "103.00"
    assert response.json()["status"] == "PENDING"


def test_invalid_transfer_amount():
    response = client.post("/transfers", json={
        "customerId": 1,
        "recipientId": 1,
        "amount": 5
    })

    assert response.status_code == 422


def test_recipient_must_belong_to_customer():
    response = client.post("/transfers", json={
        "customerId": 1,
        "recipientId": 3,
        "amount": 100
    })

    assert response.status_code == 400
