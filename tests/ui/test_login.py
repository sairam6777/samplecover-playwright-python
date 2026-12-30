import re

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.mark.smoke
def test_member_can_sign_in(claims_page):
    expect(claims_page.page).to_have_url(re.compile(r"/claims$"))
    expect(claims_page.page.get_by_text("Welcome, Alex Sample")).to_be_visible()


@pytest.mark.parametrize("email,password", [
    ("member@example.com", "wrong-password"),
    ("nobody@example.com", "Practice123!"),
])
def test_invalid_credentials_are_rejected(page: Page, email, password):
    login = LoginPage(page)
    login.open()
    login.sign_in(email, password)
    expect(login.error).to_have_text("Invalid email or password")


def test_claims_page_requires_sign_in(page: Page):
    page.goto("/claims")
    expect(page.get_by_role("button", name="Sign in")).to_be_visible()
