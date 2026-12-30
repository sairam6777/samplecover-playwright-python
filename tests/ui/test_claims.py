import re

import pytest
from playwright.sync_api import Route, expect


@pytest.mark.smoke
def test_approved_claim_appears_in_history(claims_page, recent_date):
    claims_page.submit_claim("dental", 100, recent_date)
    expect(claims_page.status).to_have_text(re.compile(r"approved\. Benefit \$60\.00"))
    expect(claims_page.history_rows).to_have_count(1)


def test_duplicate_claim_is_rejected(claims_page, recent_date):
    claims_page.submit_claim("dental", 100, recent_date)
    expect(claims_page.history_rows).to_have_count(1)
    claims_page.submit_claim("dental", 100, recent_date)
    expect(claims_page.status).to_have_text("Duplicate claim")
    expect(claims_page.history_rows).to_have_count(1)


def test_network_failure_shows_friendly_message(claims_page, recent_date):
    def fail_posts(route: Route):
        if route.request.method == "POST":
            route.abort()
        else:
            route.continue_()

    claims_page.page.route("**/api/claims", fail_posts)
    claims_page.submit_claim("physio", 80, recent_date)
    expect(claims_page.status).to_have_text("Something went wrong. Please try again.")
