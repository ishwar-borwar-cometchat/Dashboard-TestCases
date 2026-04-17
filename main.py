"""Main entry point for CometChat automation."""

import sys
from playwright.sync_api import sync_playwright
from pages.login_page import LoginPage
from pages.verify_page import VerifyPage
from pages.apps_page import AppsPage
from pages.base_page import BasePage
from utils.config import (
    HEADLESS,
    SLOW_MO,
    VIEWPORT_WIDTH,
    VIEWPORT_HEIGHT,
    DEFAULT_TIMEOUT,
)
from utils.session import save_session, load_session_context, has_saved_session

LOGIN_URL = "https://appnew.cometchat.com/login"
APPS_URL = "https://appnew.cometchat.com/apps"


def do_login(page, email, password):
    """Handle the full login + verification flow."""
    base = BasePage(page)
    base.navigate(LOGIN_URL)

    login = LoginPage(page)
    login.inspect_page()
    login.login_with_email(email, password)

    # Handle verification if needed
    current_url = base.get_current_url()
    if "/verify-account" in current_url:
        print("\n--- Email verification required ---")
        verify = VerifyPage(page)
        verify.inspect_page()

        print("\n" + "=" * 60)
        print("Check your email for the 6-digit verification code.")
        print("=" * 60)
        code = input("Enter the 6-digit code: ").strip()
        verify.verify_email(code)


def main():
    # Usage:
    #   First run:        python3 main.py <EMAIL> <PASSWORD>
    #   With session:     python3 main.py
    if len(sys.argv) < 3 and not has_saved_session():
        print("Usage: python3 main.py <EMAIL> <PASSWORD>")
        print('Example: python3 main.py "user@example.com" "password"')
        print("\nAfter first login, session is saved automatically.")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, slow_mo=SLOW_MO)
        viewport = {"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT}

        # Load saved session or create fresh context
        if has_saved_session():
            print("Found saved session — loading...")
            context = load_session_context(browser, viewport)
        else:
            context = browser.new_context(viewport=viewport)

        page = context.new_page()
        page.set_default_timeout(DEFAULT_TIMEOUT)
        base = BasePage(page)

        # Try saved session first
        if has_saved_session():
            base.navigate(APPS_URL)
            page.wait_for_timeout(3000)
            current_url = base.get_current_url()
            print(f"Landed on: {current_url}")

            if "/login" in current_url or "/signup" in current_url or "/verify" in current_url:
                print("Session expired — logging in again...")
                if len(sys.argv) >= 3:
                    do_login(page, sys.argv[1], sys.argv[2])
                else:
                    print("Please provide credentials: python3 main.py <EMAIL> <PASSWORD>")
                    browser.close()
                    sys.exit(1)
            else:
                print("Session is valid — skipped login!")
        else:
            # Fresh login
            do_login(page, sys.argv[1], sys.argv[2])

        # Save session after successful auth
        save_session(context)

        # Navigate to apps page
        current_url = base.get_current_url()
        if "/apps" not in current_url:
            print(f"\nNavigating to: {APPS_URL}")
            base.navigate(APPS_URL)

        # Search and click on the target app
        apps = AppsPage(page)
        apps.inspect_page()
        apps.click_app_by_id("2537765611325aaf")

        # Inspect the page after clicking the app
        print("\n--- Inspecting page after app selection ---")
        base.inspect_page()
        base.take_screenshot("app_detail_page")

        # Keep browser open
        input("\nPress Enter to close the browser...")
        browser.close()


if __name__ == "__main__":
    main()
