"""Moderation tab — Test pagination across Flagged, Blocked, Reviewed tabs."""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from playwright.sync_api import sync_playwright
from pages.base_page import BasePage
from utils.config import HEADLESS, SLOW_MO, VIEWPORT_WIDTH, VIEWPORT_HEIGHT, DEFAULT_TIMEOUT
from utils.session import save_session, load_session_context, has_saved_session
from utils.report import generate_report

APP_ID = "2537765611325aaf"
BASE_URL = "https://appnew.cometchat.com"
APPS_URL = f"{BASE_URL}/apps"
MODERATION_URL = f"{BASE_URL}/app/{APP_ID}/moderation/flagged-messages"
SCREENSHOT_DIR = "tabs/moderation/pagination/screenshots"

TAB_KEYS = {
    "Flagged": "flagged-messages",
    "Blocked": "blocked-messages",
    "Reviewed": "reviewed-messages",
}
steps = []


def add_step(name, status, url, details, screenshot=None, duration=None):
    steps.append({"name": name, "status": status, "url": url,
                  "details": details, "screenshot": screenshot, "duration": duration})


def take_ss(page, name):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    safe = name[:80].replace("/", "_").replace("\n", "_").replace(" ", "_")
    filename = f"{safe}.png"
    page.screenshot(path=f"{SCREENSHOT_DIR}/{filename}", full_page=True)
    print(f"  Screenshot: {SCREENSHOT_DIR}/{filename}")
    return filename


def dismiss_popups(page):
    """Aggressively dismiss any modal/popup/overlay."""
    # Try Escape first
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    # Force-remove any ant-modal overlays via JS
    page.evaluate("""() => {
        document.querySelectorAll('.ant-modal-wrap, .ant-modal-mask, [class*="overlay"], [class*="Overlay"]').forEach(el => {
            el.style.display = 'none';
            el.style.pointerEvents = 'none';
        });
    }""")
    page.wait_for_timeout(500)


def get_visible_table(page):
    """Get data from the currently visible table."""
    return page.evaluate("""() => {
        const tables = document.querySelectorAll('.DataTableListing');
        let t = null;
        for (const el of tables) { if (el.offsetParent !== null) { t = el; break; } }
        if (!t) return { found: false, rows: 0 };
        const rows = t.querySelectorAll('table tbody tr');
        return {
            found: true,
            rows: rows.length,
            firstRow: rows[0]?.innerText?.trim().substring(0, 150) || '',
            lastRow: rows[rows.length - 1]?.innerText?.trim().substring(0, 150) || '',
        };
    }""")


def get_pagination(page):
    """Get pagination state from the visible pagination."""
    return page.evaluate("""() => {
        const pags = document.querySelectorAll('.ant-pagination');
        let p = null;
        for (const el of pags) { if (el.offsetParent !== null) { p = el; break; } }
        if (!p) return { found: false };

        const prev = p.querySelector('.ant-pagination-prev');
        const next = p.querySelector('.ant-pagination-next');
        const active = p.querySelector('.ant-pagination-item-active');
        const items = Array.from(p.querySelectorAll('.ant-pagination-item'));
        const pageNums = items.map(i => parseInt(i.innerText.trim())).filter(n => !isNaN(n));

        return {
            found: true,
            currentPage: active ? parseInt(active.innerText.trim()) : null,
            totalPages: pageNums.length > 0 ? Math.max(...pageNums) : 0,
            pageNums: pageNums,
            prevDisabled: prev ? prev.classList.contains('ant-pagination-disabled') : true,
            nextDisabled: next ? (next.classList.contains('ant-pagination-disabled') || next.getAttribute('aria-disabled') === 'true') : true,
            nextClasses: next ? next.className : '',
            nextAriaDisabled: next ? next.getAttribute('aria-disabled') : null,
        };
    }""")


def click_pagination(page, action):
    """Click next, prev, or a page number."""
    if action == "next":
        page.evaluate("""() => {
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {
                if (p.offsetParent !== null) {
                    p.querySelector('.ant-pagination-next')?.click();
                    break;
                }
            }
        }""")
    elif action == "prev":
        page.evaluate("""() => {
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {
                if (p.offsetParent !== null) {
                    p.querySelector('.ant-pagination-prev')?.click();
                    break;
                }
            }
        }""")
    else:
        # Page number
        page.evaluate(f"""() => {{
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {{
                if (p.offsetParent !== null) {{
                    p.querySelector('.ant-pagination-item-{action}')?.click();
                    break;
                }}
            }}
        }}""")
    page.wait_for_timeout(3000)


def is_empty_state(page):
    """Check if the page shows an empty state message."""
    text = page.inner_text("body").lower()
    empty_msgs = ["nothing's flagged", "nothing blocked", "no reviews yet",
                  "messages that break rules will appear here",
                  "blocked messages will appear here",
                  "reviewed messages will show up here"]
    return any(msg in text for msg in empty_msgs)


def test_pagination_on_tab(page, tab_name):
    """Full pagination test on a specific tab."""
    tab_key = TAB_KEYS[tab_name]
    print(f"\n{'=' * 60}")
    print(f"TESTING PAGINATION: {tab_name}")
    print(f"{'=' * 60}")

    # Click tab
    start = time.time()
    dismiss_popups(page)

    # Check if tab is already active
    is_active = page.evaluate(f"""() => {{
        const tab = document.querySelector("[data-node-key='{tab_key}']");
        return tab ? tab.classList.contains('ant-tabs-tab-active') : false;
    }}""")

    if not is_active:
        page.evaluate(f"""() => {{
            const tab = document.querySelector("[data-node-key='{tab_key}']");
            if (tab) tab.click();
        }}""")
    page.wait_for_timeout(3000)

    ss = take_ss(page, f"{tab_name.lower()}_01_initial")
    add_step(f"Open {tab_name} Tab", "pass", page.url, f"{tab_name} tab loaded", ss, time.time() - start)

    # Check empty state
    if is_empty_state(page):
        add_step(f"{tab_name} — Empty State", "info", page.url,
                 f"Tab has no data. Pagination not applicable.", ss)
        return

    # Page 1 checks
    table1 = get_visible_table(page)
    pag1 = get_pagination(page)

    if not pag1["found"]:
        add_step(f"{tab_name} — No Pagination", "fail" if table1["rows"] >= 10 else "info",
                 page.url, f"No pagination found. Rows: {table1['rows']}")
        return

    add_step(f"{tab_name} — Page 1 State", "info", page.url,
             f"Rows: {table1['rows']} | Current page: {pag1['currentPage']} | "
             f"Total pages: {pag1['totalPages']} | Pages: {pag1['pageNums']}\n"
             f"Prev disabled: {pag1['prevDisabled']} | Next disabled: {pag1['nextDisabled']}\n"
             f"First row: {table1['firstRow'][:100]}")

    # TEST: Page 1 active
    if pag1["currentPage"] == 1:
        add_step(f"✅ {tab_name} — Page 1 is active on load", "pass", page.url,
                 "First page is correctly selected on initial load")
    else:
        add_step(f"❌ {tab_name} — Page 1 NOT active on load", "fail", page.url,
                 f"Expected page 1, got page {pag1['currentPage']}")

    # TEST: Prev disabled on page 1
    if pag1["prevDisabled"]:
        add_step(f"✅ {tab_name} — Prev disabled on page 1", "pass", page.url,
                 "Previous button correctly disabled on first page")
    else:
        add_step(f"❌ {tab_name} — Prev NOT disabled on page 1", "fail", page.url,
                 "Previous button should be disabled on first page")

    # TEST: Navigate through ALL pages using Next
    if pag1["totalPages"] and pag1["totalPages"] > 1:
        current = 1
        for target_page in range(2, pag1["totalPages"] + 1):
            start_nav = time.time()
            click_pagination(page, "next")

            ss_p = take_ss(page, f"{tab_name.lower()}_page{target_page}")
            table_p = get_visible_table(page)
            pag_p = get_pagination(page)

            # Only check: did the page number advance and does the table have rows?
            page_advanced = pag_p.get("currentPage") == target_page
            has_data = table_p["rows"] > 0
            went_empty = is_empty_state(page)

            if went_empty:
                add_step(f"🐛 BUG: {tab_name} — Page {target_page} shows empty state", "fail", page.url,
                         f"Clicking Next to page {target_page} shows empty state.\n"
                         f"Pagination says page {target_page} exists but there's no data.",
                         ss_p, time.time() - start_nav)
                # Reset back to moderation for next tab
                page.goto(MODERATION_URL, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)
                return
            elif page_advanced and has_data:
                add_step(f"✅ {tab_name} — Page {target_page} loaded", "pass", page.url,
                         f"Page {target_page} active | Rows: {table_p['rows']}",
                         ss_p, time.time() - start_nav)
            elif not page_advanced:
                add_step(f"❌ {tab_name} — Page did not advance to {target_page}", "fail", page.url,
                         f"Expected page {target_page}, got {pag_p.get('currentPage')} | Rows: {table_p['rows']}",
                         ss_p, time.time() - start_nav)
            else:
                add_step(f"✅ {tab_name} — Page {target_page} loaded", "pass", page.url,
                         f"Page active: {pag_p.get('currentPage')} | Rows: {table_p['rows']}",
                         ss_p, time.time() - start_nav)
            current = target_page

        # TEST: Next disabled on last page
        pag_last = get_pagination(page)
        if pag_last.get("found"):
            if pag_last["nextDisabled"]:
                add_step(f"✅ {tab_name} — Next disabled on last page", "pass", page.url,
                         f"Next button correctly disabled on page {pag_last['currentPage']}")
            else:
                # This is the real test — click Next on last page
                click_pagination(page, "next")
                after_empty = is_empty_state(page)
                ss_bug = take_ss(page, f"{tab_name.lower()}_next_on_last_page_BUG")

                if after_empty:
                    add_step(
                        f"🐛 BUG: {tab_name} — Next on last page shows empty state", "fail", page.url,
                        f"VERIFIED BUG: Next button is NOT disabled on the last page.\n"
                        f"Clicking Next shows empty state instead of staying on last page.\n\n"
                        f"Expected: Next button should be disabled on the last page.\n"
                        f"Actual: Button is enabled, clicking it breaks the view.",
                        ss_bug)
                else:
                    # Next is enabled but doesn't break anything — cosmetic issue
                    add_step(f"⚠️ {tab_name} — Next enabled on last page (cosmetic)", "info", page.url,
                             f"Next button is enabled on last page but clicking doesn't break the view.\n"
                             f"Ideally it should be disabled for better UX.", ss_bug)

                # Reset for next tab
                page.goto(MODERATION_URL, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)
                return

    # TEST: Click Prev to go back to page 1
    if pag1["totalPages"] and pag1["totalPages"] > 1:
        start_prev = time.time()
        click_pagination(page, "prev")
        pag_prev = get_pagination(page)
        prev_page = pag_prev.get("currentPage")

        if prev_page and prev_page < pag1["totalPages"]:
            add_step(f"✅ {tab_name} — Prev navigates back", "pass", page.url,
                     f"Previous button works. Now on page {prev_page}",
                     duration=time.time() - start_prev)
        else:
            add_step(f"❌ {tab_name} — Prev did not go back", "fail", page.url,
                     f"Expected to go back, still on page {prev_page}")

        # Go back to page 1
        click_pagination(page, 1)
        page.wait_for_timeout(2000)

    print(f"  {tab_name} pagination testing complete")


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

        base.navigate(APPS_URL)
        page.wait_for_timeout(3000)
        if "/login" in base.get_current_url():
            print("Session expired. Run main.py to login again.")
            browser.close()
            sys.exit(1)

        print("Session valid — starting Moderation pagination testing...\n")
        page.wait_for_timeout(3000)
        dismiss_popups(page)

        page.fill("input[placeholder='Search']", APP_ID)
        page.wait_for_timeout(2000)
        page.locator(f"text={APP_ID}").first.click()
        page.wait_for_timeout(5000)

        print("\n" + "=" * 60)
        print("MODERATION — PAGINATION TESTING")
        print("=" * 60)

        base.navigate(MODERATION_URL)
        page.wait_for_timeout(3000)
        dismiss_popups(page)

        ss = take_ss(page, "00_moderation_initial")
        add_step("Navigate to Moderation", "pass", page.url, "Moderation page loaded", ss)

        for tab_name in TAB_KEYS:
            test_pagination_on_tab(page, tab_name)

        print("\n" + "=" * 60)
        print("MODERATION PAGINATION TESTING COMPLETE")
        print("=" * 60)

        generate_report("Moderation", steps,
                        screenshot_dir=SCREENSHOT_DIR,
                        output_dir="tabs/moderation/pagination")

        save_session(context)
        browser.close()


if __name__ == "__main__":
    main()
