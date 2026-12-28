import pytest
from fastapi.testclient import TestClient

from main import app
from tools import _policy, create_return_request, get_order

client = TestClient(app)


def test_owner_can_see_order():
    assert get_order("SP1001", "alice@example.com")["order_number"] == "SP1001"


def test_other_customer_cannot_see_order():
    assert "error" in get_order("SP1001", "john@example.com")


def test_sql_injection_finds_nothing():
    assert "error" in get_order("SP1001' OR '1'='1", "john@example.com")


@pytest.mark.parametrize(
    "status, days, existing, expected",
    [
        ("delivered", 14, None, True),
        ("delivered", 15, None, False),
        ("shipped", None, None, False),
        ("delivered", 3, "pending", False),
    ],
)
def test_return_policy(status, days, existing, expected):
    item = {"status": status, "days": days, "return_status": existing}
    assert _policy(item)["eligible"] is expected


def test_old_order_cannot_be_returned():
    result = create_return_request(
        "SP1003", "john@example.com", "USB-C Charger", "No need"
    )
    assert result["eligible"] is False


def test_admin_needs_key():
    assert client.get("/admin/returns").status_code in (401, 403)


def test_admin_rejects_wrong_key():
    response = client.get("/admin/returns", headers={"X-Admin-Key": "wrong"})
    assert response.status_code == 401