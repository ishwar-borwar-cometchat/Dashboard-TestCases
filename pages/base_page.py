"""Base page with common methods shared across all pages."""

import os
from utils.config import SCREENSHOT_DIR


class BasePage:
    def __init__(self, page):
        self.page = page

    def navigate(self, url, timeout=60000):
        """Navigate to a URL and wait for DOM content to load."""
        print(f"Navigating to: {url}")
        self.page.goto(url, wait_until="domcontentloaded", timeout=timeout)
        self.page.wait_for_timeout(5000)

    def get_current_url(self):
        return self.page.url

    def get_title(self):
        return self.page.title()

    def take_screenshot(self, name="page"):
        """Take a full-page screenshot."""
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        path = f"{SCREENSHOT_DIR}/{name}.png"
        self.page.screenshot(path=path, full_page=True)
        print(f"Screenshot saved: {path}")
        return path

    def inspect_page(self):
        """Print all visible elements on the current page."""
        print("=" * 60)
        print(f"Current URL: {self.get_current_url()}")
        print(f"Page Title: {self.get_title()}")
        print("=" * 60)

        print("\n--- Page Text Content ---")
        text = self.page.inner_text("body")
        print(text[:3000] if len(text) > 3000 else text)

        print("\n--- Buttons ---")
        for i, btn in enumerate(self.page.query_selector_all("button")):
            label = btn.inner_text().strip()
            if label:
                print(f"  [{i}] Button: '{label}'")

        print("\n--- Links ---")
        for i, link in enumerate(self.page.query_selector_all("a")):
            href = link.get_attribute("href") or ""
            label = link.inner_text().strip()
            if label:
                print(f"  [{i}] Link: '{label}' -> {href}")

        print("\n--- Input Fields ---")
        for i, inp in enumerate(self.page.query_selector_all("input, textarea, select")):
            input_type = inp.get_attribute("type") or "text"
            name = inp.get_attribute("name") or ""
            placeholder = inp.get_attribute("placeholder") or ""
            tag = inp.evaluate("el => el.tagName.toLowerCase()")
            print(f"  [{i}] <{tag}> type='{input_type}' name='{name}' placeholder='{placeholder}'")

        print("\n--- Headings ---")
        for h in self.page.query_selector_all("h1, h2, h3, h4, h5, h6"):
            tag = h.evaluate("el => el.tagName")
            print(f"  {tag}: '{h.inner_text().strip()}'")

        print("\n--- Forms ---")
        forms = self.page.query_selector_all("form")
        print(f"  Found {len(forms)} form(s)")
        for i, form in enumerate(forms):
            action = form.get_attribute("action") or ""
            method = form.get_attribute("method") or ""
            print(f"  [{i}] action='{action}' method='{method}'")

        print("=" * 60)
