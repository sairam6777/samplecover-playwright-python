from playwright.sync_api import Page


class ClaimsPage:
    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Your extras claims")
        self.status = page.get_by_role("status")
        self.history_rows = page.get_by_role("table", name="Claim history").locator("tbody tr")
        self.limits = page.get_by_role("list", name="Remaining limits")

    def submit_claim(self, category: str, amount: float, service_date: str) -> None:
        self.page.get_by_label("Category").select_option(category)
        self.page.get_by_label("Amount").fill(str(amount))
        self.page.get_by_label("Service date").fill(service_date)
        self.page.get_by_role("button", name="Submit claim").click()
