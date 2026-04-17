"""Apps page - handles application listing and selection."""

from pages.base_page import BasePage


class AppsPage(BasePage):
    # Locators
    SEARCH_INPUT = "input[placeholder='Search']"
    CREATE_APP_BTN = "button:has-text('Create New App')"

    def __init__(self, page):
        super().__init__(page)

    def is_on_apps_page(self):
        """Check if we are on the apps page."""
        return "/apps" in self.get_current_url()

    def search_app(self, query):
        """Search for an app by name or ID."""
        print(f"Searching for: {query}")
        self.page.fill(self.SEARCH_INPUT, query)
        self.page.wait_for_timeout(2000)

    def click_app_by_id(self, app_id):
        """Search for an app by ID and click on it."""
        print(f"\n--- Searching and clicking app: {app_id} ---")
        self.search_app(app_id)
        self.take_screenshot("search_results")

        # Click on the app card containing the app ID
        app_card = self.page.locator(f"text={app_id}").first
        if app_card.is_visible():
            print(f"Found app with ID: {app_id} — clicking...")
            app_card.click()
            self.page.wait_for_timeout(5000)
            print(f"After click - landed on: {self.get_current_url()}")
            self.take_screenshot("app_detail")
        else:
            print(f"ERROR: App with ID '{app_id}' not found on the page")
