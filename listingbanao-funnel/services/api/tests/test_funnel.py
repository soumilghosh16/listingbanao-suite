from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_plans():
    r = client.get("/api/plans")
    assert r.status_code == 200
    data = r.json()
    assert "starter" in data
    assert data["pro"]["amount_inr"] == 19999


def test_mock_checkout_flow():
    r = client.post("/api/create-order", json={"plan": "starter", "email": "test@example.com"})
    assert r.status_code == 200
    order = r.json()
    r2 = client.post(
        "/api/verify-payment",
        json={
            "plan": "starter",
            "email": "test@example.com",
            "razorpay_order_id": order["order_id"],
            "razorpay_payment_id": "pay_test_123",
            "razorpay_signature": "mock",
        },
    )
    assert r2.status_code == 200
    body = r2.json()
    assert body["status"] == "paid"
    assert body["license_key"].startswith("LB-")
