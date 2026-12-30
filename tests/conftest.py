import threading
from datetime import date, timedelta

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from app.server import make_server
from pages.claims_page import ClaimsPage
from pages.login_page import LoginPage

MEMBER = {"email": "member@example.com", "password": "Practice123!"}


@pytest.fixture(scope="session")
def base_url():
    """Start the practice app on a free port. Each xdist worker gets its own."""
    server = make_server(port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="session")
def api(playwright: Playwright, base_url: str):
    context = playwright.request.new_context(base_url=base_url)
    yield context
    context.dispose()


@pytest.fixture(autouse=True)
def clean_data(api: APIRequestContext):
    assert api.post("/api/test/reset").ok


@pytest.fixture
def auth_headers(api: APIRequestContext):
    token = api.post("/api/login", data=MEMBER).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def recent_date():
    return (date.today() - timedelta(days=1)).isoformat()


@pytest.fixture
def claims_page(page: Page) -> ClaimsPage:
    login = LoginPage(page)
    login.open()
    login.sign_in(**MEMBER)
    claims = ClaimsPage(page)
    claims.heading.wait_for()
    return claims
