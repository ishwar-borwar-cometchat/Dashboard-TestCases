"""Deep exploration of the Overview tab - click everything, handle popups, generate report."""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from playwright.sync_api import sync_playwright
from pages.base_page import BasePage
from utils.config import (
    HEADLESS,
    SLOW_MO,
    VIEWPORT_WIDTH,
    VIEWPORT_HEIGHT,
    DEFAULT_TIMEOUT,
)
from utils.session import save_session, load_session_context, has_saved_session
from utils.report import generate_report

APP_ID = "2537765611325aaf"
BASE_URL = "https://appnew.cometchat.com"
OVERVIEW_URL = f"{BASE_URL}/app/{APP_ID}/overview"
APPS_URL = f"{BASE_URL}/apps"
SCREENSHOT_DIR = "tabs/overview/screenshots"

# Collect steps for the report
steps = []


def add_step(name, status, url, details, screenshot=None, duration=None):
    """Add a step to the report."""
    steps.append({
        "name": name,
        "status": status,
        "url": url,
        "details": details,
        "screenshot": screenshot,
        "duration": duration,
    })


def take_ss(page, name):
    """Take a screenshot with a descriptive name. Returns filename."""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    safe = name[:80].replace("/", "_").replace("\n", "_")
    filename = f"{safe}.png"
    path = f"{SCREENSHOT_DIR}/{filename}"
    page.screenshot(path=path, full_page=True)
    print(f"  Screenshot: {path}")
    return filename


def check_for_popup(page):
    """Check if any modal/dialog/popup appeared and inspect it."""
    modal_selectors = [
        "[role='dialog']", "[role='alertdialog']",
        ".modal", "[class*='modal']", "[class*='Modal']",
        "[class*='popup']", "[class*='Popup']",
        "[class*='overlay']", "[class*='Overlay']",
        "[class*='drawer']", "[class*='Drawer']",
    ]
    for selector in modal_selectors:
        modal = page.query_selector(selector)
        if modal and modal.is_visible():
            text = modal.inner_text().strip()
            print(f"\n  >>> POPUP/MODAL DETECTED ({selector}) <<<")
            print(f"  Modal text: {text[:500]}")

            modal_details = f"Modal ({selector}):\n{text[:500]}"

            # Collect modal buttons
            for i, btn in enumerate(modal.query_selector_all("button")):
                label = btn.inner_text().strip()
                if label:
                    modal_details += f"\nButton [{i}]: '{label}'"

            ss = take_ss(page, "popup_detected")
            add_step("Popup/Modal Detected", "info", page.url, modal_details, ss)

            # Try to close
            close_selectors = [
                "button[aria-label='Close']", "button[aria-label='close']",
                "[class*='close']", "[class*='Close']",
                "button:has-text('Close')", "button:has-text('Cancel')",
            ]
            for close_sel in close_selectors:
                close_btn = page.query_selector(close_sel)
                if close_btn and close_btn.is_visible():
                    close_btn.click()
                    page.wait_for_timeout(1000)
                    return True

            page.keyboard.press("Escape")
            page.wait_for_timeout(1000)
            return True
    return False


def click_and_inspect(page, base, element_type, selector, label, index):
    """Click an element, inspect what happens, handle popups, go back if navigated."""
    original_url = page.url
    start = time.time()
    print(f"\n{'─' * 50}")
    print(f"  Clicking {element_type} [{index}]: '{label}'")

    try:
        el = page.locator(selector).first
        if not el.is_visible():
            add_step(f"Click {element_type}: '{label}'", "info", original_url, "Skipped — not visible")
            return

        el.click()
        page.wait_for_timeout(3000)
        duration = time.time() - start
        new_url = page.url
        print(f"  After click URL: {new_url}")

        popup_found = check_for_popup(page)

        if popup_found:
            ss = take_ss(page, f"after_click_{element_type}_{index}")
            add_step(f"Click {element_type}: '{label}'", "pass", new_url,
                     f"Clicked — popup appeared and was handled", ss, duration)
        elif new_url != original_url:
            ss = take_ss(page, f"navigated_{element_type}_{index}")
            text = page.inner_text("body")[:800]
            add_step(f"Click {element_type}: '{label}'", "pass", new_url,
                     f"Navigated to: {new_url}\n\nPage content:\n{text}", ss, duration)
            page.goto(OVERVIEW_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
        else:
            ss = take_ss(page, f"after_click_{element_type}_{index}")
            add_step(f"Click {element_type}: '{label}'", "pass", new_url,
                     "Clicked — stayed on same page (external link or UI toggle)", ss, duration)

    except Exception as e:
        duration = time.time() - start
        add_step(f"Click {element_type}: '{label}'", "fail", original_url, f"ERROR: {e}", duration=duration)


def explore_overview(page, base):
    """Deep dive into the Overview tab."""
    print("\n" + "=" * 60)
    print("DEEP EXPLORATION: Overview Tab")
    print("=" * 60)

    start = time.time()
    base.navigate(OVERVIEW_URL)
    page.wait_for_timeout(3000)

    # Initial page load
    ss = take_ss(page, "01_initial_load")
    text = page.inner_text("body")
    add_step("Page Load — Overview", "pass", page.url,
             f"Page loaded successfully\n\nContent:\n{text[:1500]}", ss, time.time() - start)

    base.inspect_page()

    # PHASE 1: Buttons
    print("\n\n>>> PHASE 1: Clicking all BUTTONS <<<")
    buttons = page.query_selector_all("button")
    button_info = []
    for i, btn in enumerate(buttons):
        label = btn.inner_text().strip()
        if label and btn.is_visible():
            button_info.append((i, label))

    add_step("Discover Buttons", "info", page.url,
             f"Found {len(button_info)} visible buttons:\n" + "\n".join(f"  [{i}] {l}" for i, l in button_info))

    for i, label in button_info:
        if label in ["Report an issue"]:
            continue
        click_and_inspect(page, base, "button", f"button >> nth={i}", label, i)

    # PHASE 2: Links
    print("\n\n>>> PHASE 2: Clicking all LINKS (non-sidebar) <<<")
    links = page.query_selector_all("a")
    link_info = []
    for i, link in enumerate(links):
        href = link.get_attribute("href") or ""
        label = link.inner_text().strip()
        if label and link.is_visible() and href:
            sidebar_paths = [
                "/overview", "/users", "/messaging-get-started",
                "/chats", "/chat-features", "/moderation",
                "/analytics", "/chat-settings", "/calling-get-started",
                "/ai-agents", "/byo-agents", "/notification-engine",
                "/application", "/profile",
            ]
            is_sidebar = any(href.endswith(p) or p in href for p in sidebar_paths)
            if not is_sidebar:
                link_info.append((i, label, href))

    add_step("Discover Links", "info", page.url,
             f"Found {len(link_info)} non-sidebar links:\n" + "\n".join(f"  [{i}] {l} -> {h}" for i, l, h in link_info))

    for i, label, href in link_info:
        click_and_inspect(page, base, "link", f"a >> nth={i}", f"{label} ({href})", i)

    # PHASE 3: Inputs
    print("\n\n>>> PHASE 3: Checking INPUT FIELDS <<<")
    inputs_detail = []
    inputs = page.query_selector_all("input, textarea, select")
    for i, inp in enumerate(inputs):
        if inp.is_visible():
            inp_type = inp.get_attribute("type") or "text"
            name = inp.get_attribute("name") or ""
            placeholder = inp.get_attribute("placeholder") or ""
            tag = inp.evaluate("el => el.tagName.toLowerCase()")
            inputs_detail.append(f"[{i}] <{tag}> type='{inp_type}' name='{name}' placeholder='{placeholder}'")

    add_step("Discover Input Fields", "info", page.url,
             f"Found {len(inputs_detail)} visible inputs:\n" + "\n".join(inputs_detail))

    # PHASE 4: Dropdowns
    print("\n\n>>> PHASE 4: Checking DROPDOWNS <<<")
    selects = page.query_selector_all("select, [role='listbox'], [role='combobox']")
    dropdown_detail = []
    for i, sel in enumerate(selects):
        if sel.is_visible():
            dropdown_detail.append(f"[{i}] {sel.inner_text().strip()[:100]}")

    add_step("Discover Dropdowns", "info", page.url,
             f"Found {len(dropdown_detail)} dropdowns" + ("\n" + "\n".join(dropdown_detail) if dropdown_detail else ""))

    # Final state
    ss = take_ss(page, "99_final_state")
    add_step("Final State", "pass", page.url, "Exploration complete", ss)

    print("\n" + "=" * 60)
    print("OVERVIEW EXPLORATION COMPLETE")
    print("=" * 60)


def main():
    if not has_saved_session():
        print("No saved session. Run main.py first to login.")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, slow_mo=SLOW_MO)
        viewport = {"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT}
        context = load_session_context(browser, viewport)
        page = context.new_page()
        page.set_default_timeout(DEFAULT_TIMEOUT)
        base = BasePage(page)

        # Verify session
        base.navigate(APPS_URL)
        page.wait_for_timeout(3000)
        if "/login" in base.get_current_url():
            print("Session expired. Run main.py to login again.")
            browser.close()
            sys.exit(1)

        print("Session valid — starting Overview deep exploration...\n")

        # Handle any popup/modal on apps page
        page.wait_for_timeout(3000)
        check_for_popup(page)

        modal_wrap = page.query_selector(".ant-modal-wrap")
        if modal_wrap and modal_wrap.is_visible():
            print("Ant modal detected — dismissing...")
            page.keyboard.press("Escape")
            page.wait_for_timeout(1000)

        # Search and click the app
        page.fill("input[placeholder='Search']", APP_ID)
        page.wait_for_timeout(2000)
        page.locator(f"text={APP_ID}").first.click()
        page.wait_for_timeout(5000)

        # Explore Overview
        explore_overview(page, base)

        # Generate HTML report
        generate_report("Overview", steps, screenshot_dir="tabs/overview/screenshots", output_dir="tabs/overview")

        save_session(context)
        browser.close()


if __name__ == "__main__":
    main()
