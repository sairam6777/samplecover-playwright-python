from datetime import date, timedelta

import pytest

pytestmark = pytest.mark.api


def submit(api, headers, **claim):
    return api.post("/api/claims", headers=headers, data=claim)


def test_claims_require_authentication(api):
    assert api.get("/api/claims").status == 401


def test_benefit_is_sixty_percent(api, auth_headers, recent_date):
    response = submit(api, auth_headers, category="optical", amount=200, service_date=recent_date)
    assert response.status == 201
    assert response.json()["benefit"] == 120


def test_benefit_is_capped_at_annual_limit(api, auth_headers, recent_date):
    response = submit(api, auth_headers, category="optical", amount=1000, service_date=recent_date)
    assert response.json()["benefit"] == 300

    second = submit(api, auth_headers, category="optical", amount=50, service_date=recent_date)
    assert second.status == 422
    assert second.json()["error"] == "Annual limit reached"


@pytest.mark.parametrize("days_after_start,expected", [(59, 422), (60, 201)])
def test_dental_waiting_period_boundary(api, auth_headers, days_after_start, expected):
    service_date = (date(2025, 1, 1) + timedelta(days=days_after_start)).isoformat()
    response = submit(api, auth_headers, category="dental", amount=100, service_date=service_date)
    assert response.status == expected


@pytest.mark.parametrize("amount", [0, -5, "abc", 100001])
def test_invalid_amounts_are_rejected(api, auth_headers, recent_date, amount):
    response = submit(api, auth_headers, category="dental", amount=amount, service_date=recent_date)
    assert response.status == 422


def test_future_service_date_is_rejected(api, auth_headers):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = submit(api, auth_headers, category="dental", amount=100, service_date=tomorrow)
    assert response.status == 422
