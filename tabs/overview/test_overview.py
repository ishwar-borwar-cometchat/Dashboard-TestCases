"""Test: Deep exploration of the Overview tab."""

import pytest
from playwright.sync_api import Page, expect

APP_ID = "2537765611325aaf"
BASE_URL = "https://appnew.cometchat.com"
OVERVIEW_URL = f"{BASE_URL}/app/{APP_ID}/overview"
APPS_URL = f"{BASE_URL}/apps"


@pytest.fixture(autouse=True)
def navigate_to_overview(page: Page):
    """Navigate to the app's Overview page before each test."""
    page.goto(APPS_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Dismiss any modal/popup
    modal = page.query_selector(".ant-modal-wrap")
    if modal and modal.is_visible():
        page.keyboard.press("Escape")
        page.wait_for_timeout(1000)

    # Search and click the app
    page.fill("input[placeholder='Search']", APP_ID)
    page.wait_for_timeout(2000)
    page.locator(f"text={APP_ID}").first.click()
    page.wait_for_timeout(3000)

    # Navigate to Overview
    page.goto(OVERVIEW_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)


class TestOverviewPageLoad:
    """Verify the Overview page loads correctly."""

    def test_overview_url(self, page: Page):
        """Overview page should load at the correct URL."""
        assert "/overview" in page.url

    def test_page_title(self, page: Page):
        """Page title should be CometChat Dashboard."""
        assert page.title() == "CometChat Dashboard"

    def test_dashboard_heading_visible(self, page: Page):
        """Dashboard content should be visible."""
        text = page.inner_text("body")
        assert "Dashboard" in text

    def test_app_id_displayed(self, page: Page):
        """App ID should be displayed on the page."""
        text = page.inner_text("body")
        assert APP_ID in text


class TestOverviewTopBar:
    """Verify top action bar buttons."""

    def test_get_help_button_visible(self, page: Page):
        """Get Help button should be visible."""
        btn = page.locator("button:has-text('Get Help')")
        expect(btn).to_be_visible()

    def test_app_credentials_button_visible(self, page: Page):
        """App Credentials button should be visible."""
        btn = page.locator("button:has-text('App Credentials')")
        expect(btn).to_be_visible()

    def test_documentation_button_visible(self, page: Page):
        """Documentation button should be visible."""
        btn = page.locator("button:has-text('Documentation')")
        expect(btn).to_be_visible()

    def test_app_credentials_navigates(self, page: Page):
        """Clicking App Credentials should navigate to credentials page."""
        page.click("button:has-text('App Credentials')")
        page.wait_for_timeout(3000)
        assert "/credentials" in page.url

    def test_credentials_page_content(self, page: Page):
        """Credentials page should show App ID, Auth Keys, REST API Keys."""
        page.click("button:has-text('App Credentials')")
        page.wait_for_timeout(3000)
        text = page.inner_text("body")
        assert "App ID" in text
        assert "Auth Keys" in text
        assert "Rest API Keys" in text
        assert "Add Key" in text


class TestOverviewGetStarted:
    """Verify Get Started / Integrate section."""

    def test_chat_messaging_card(self, page: Page):
        """Chat & Messaging card should be visible."""
        text = page.inner_text("body")
        assert "Chat & Messaging" in text
        assert "Real-time user to user & group chats" in text

    def test_voice_video_card(self, page: Page):
        """Voice & Video Calling card should be visible."""
        text = page.inner_text("body")
        assert "Voice & Video Calling" in text
        assert "In-app calling & conferencing" in text

    def test_ai_agents_card(self, page: Page):
        """AI Agents card should be visible."""
        text = page.inner_text("body")
        assert "AI Agents" in text
        assert "Full stack AI Agents for your app" in text

    def test_byo_agents_card(self, page: Page):
        """BYO Agents card should be visible."""
        text = page.inner_text("body")
        assert "BYO Agents" in text
        assert "Integrate an existing AI agent" in text


class TestOverviewUsageStats:
    """Verify Usage section (current billing cycle)."""

    def test_mau_displayed(self, page: Page):
        """MAU metric should be displayed."""
        text = page.inner_text("body")
        assert "MAU" in text

    def test_pcc_displayed(self, page: Page):
        """PCC metric should be displayed."""
        text = page.inner_text("body")
        assert "PCC" in text

    def test_voice_minutes_displayed(self, page: Page):
        """Voice Minutes metric should be displayed."""
        text = page.inner_text("body")
        assert "Voice Minutes" in text

    def test_video_minutes_displayed(self, page: Page):
        """Video Minutes metric should be displayed."""
        text = page.inner_text("body")
        assert "Video Minutes" in text


class TestOverviewOperationalData:
    """Verify Operational Data section."""

    def test_users_active_displayed(self, page: Page):
        """Users active this month should be displayed."""
        text = page.inner_text("body")
        assert "Users active this month" in text

    def test_voice_minutes_today(self, page: Page):
        """Voice minutes today should be displayed."""
        text = page.inner_text("body")
        assert "Voice minutes today" in text

    def test_video_minutes_today(self, page: Page):
        """Video minutes today should be displayed."""
        text = page.inner_text("body")
        assert "Video minutes today" in text

    def test_recording_minutes_today(self, page: Page):
        """Recording minutes today should be displayed."""
        text = page.inner_text("body")
        assert "Recording minutes today" in text

    def test_peak_concurrent_chart(self, page: Page):
        """Peak concurrent connections chart should be present."""
        text = page.inner_text("body")
        assert "Peak concurrent connections" in text


class TestOverviewCredentials:
    """Verify Credentials section on Overview."""

    def test_app_id_in_credentials(self, page: Page):
        """App ID should be shown in credentials section."""
        text = page.inner_text("body")
        assert APP_ID in text

    def test_region_displayed(self, page: Page):
        """Region should be displayed."""
        text = page.inner_text("body")
        assert "Region" in text
        assert "US" in text

    def test_auth_key_masked(self, page: Page):
        """Auth Key should be masked."""
        text = page.inner_text("body")
        assert "Auth Key" in text
        assert "********" in text

    def test_view_all_link(self, page: Page):
        """View All link should navigate to credentials page."""
        link = page.locator("a:has-text('View All')")
        expect(link).to_be_visible()
        link.click()
        page.wait_for_timeout(3000)
        assert "/credentials" in page.url


class TestOverviewQuickLinks:
    """Verify Quick Links section."""

    def test_quick_links_present(self, page: Page):
        """All quick links should be present."""
        text = page.inner_text("body")
        expected_links = [
            "Create Support Ticket",
            "Developer Docs",
            "API Docs",
            "Sample Apps",
            "Help Center",
            "Slack Support",
            "Community",
            "Product Updates",
            "Product Feedback",
            "Status Page",
        ]
        for link_text in expected_links:
            assert link_text in text, f"Quick link '{link_text}' not found"


class TestOverviewSidebar:
    """Verify sidebar navigation is present."""

    def test_sidebar_general_section(self, page: Page):
        """Sidebar should have General section."""
        text = page.inner_text("body")
        assert "Overview" in text
        assert "User & Groups" in text

    def test_sidebar_products_section(self, page: Page):
        """Sidebar should have Products section."""
        text = page.inner_text("body")
        assert "Chat & Messaging" in text
        assert "Voice & Video Calls" in text
        assert "AI Agents" in text
        assert "BYO Agents" in text

    def test_sidebar_platform_section(self, page: Page):
        """Sidebar should have Platform Features section."""
        text = page.inner_text("body")
        assert "Moderation" in text
        assert "Notification Engine" in text
        assert "Analytics & Insights" in text

    def test_sidebar_account_section(self, page: Page):
        """Sidebar should have Account section."""
        text = page.inner_text("body")
        assert "Application" in text
        assert "Profile" in text
