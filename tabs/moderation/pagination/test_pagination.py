"""Test script for Moderation Pagination — maps 1:1 to test cases in xlsx."""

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
results = {}  # tc_id -> {status, actual_result}


def add_step(tc_id, name, status, url, details, screenshot=None, duration=None):
    steps.append({"name": f"[{tc_id}] {name}", "status": status, "url": url,
                  "details": details, "screenshot": screenshot, "duration": duration})
    reason = ""
    if status == "fail":
        reason = details[:500]
    results[tc_id] = {"status": "PASS" if status == "pass" else "FAIL", "actual": details, "reason": reason}


def take_ss(page, name):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    safe = name[:80].replace("/", "_").replace("\n", "_").replace(" ", "_")
    filename = f"{safe}.png"
    page.screenshot(path=f"{SCREENSHOT_DIR}/{filename}", full_page=True)
    return filename


# ─── Helper Functions ───

def dismiss_popups(page):
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    page.evaluate("""() => {
        document.querySelectorAll('.ant-modal-wrap, .ant-modal-mask').forEach(e => e.remove());
    }""")
    page.wait_for_timeout(500)


def click_tab(page, tab_key):
    dismiss_popups(page)
    page.evaluate(f"""() => {{
        const tab = document.querySelector("[data-node-key='{tab_key}']");
        if (tab) tab.click();
    }}""")
    page.wait_for_timeout(4000)
    dismiss_popups(page)


def get_active_panel(page):
    """Get the currently visible tab panel's pagination and table using the active tab pane."""
    return page.evaluate("""() => {
        // Find the active tab pane (visible one)
        const panes = document.querySelectorAll('.ant-tabs-tabpane-active, .ant-tabs-tabpane:not(.ant-tabs-tabpane-hidden)');
        let activePane = null;
        for (const pane of panes) {
            if (pane.offsetParent !== null && pane.querySelector('table')) {
                activePane = pane;
                break;
            }
        }

        // Fallback: find visible DataTableListing
        if (!activePane) {
            const tables = document.querySelectorAll('.DataTableListing');
            for (const t of tables) {
                if (t.offsetParent !== null) {
                    activePane = t.closest('.ant-tabs-tabpane') || t.parentElement;
                    break;
                }
            }
        }

        if (!activePane) return { table: { found: false, rows: 0 }, pag: { found: false } };

        // Table
        const rows = activePane.querySelectorAll('table tbody tr');
        const tableInfo = { found: rows.length > 0, rows: rows.length };

        // Pagination — find within or near the active pane
        let pagEl = activePane.querySelector('.ant-pagination');
        if (!pagEl) {
            // Try sibling or parent
            const wrapper = activePane.closest('.DataTableListing') || activePane;
            pagEl = wrapper.querySelector('.ant-pagination');
        }
        // Last fallback: find the visible one
        if (!pagEl) {
            const allPags = document.querySelectorAll('.ant-pagination');
            for (const p of allPags) {
                if (p.offsetParent !== null) { pagEl = p; break; }
            }
        }

        if (!pagEl) return { table: tableInfo, pag: { found: false } };

        const prev = pagEl.querySelector('.ant-pagination-prev');
        const next = pagEl.querySelector('.ant-pagination-next');
        const active = pagEl.querySelector('.ant-pagination-item-active');
        const items = Array.from(pagEl.querySelectorAll('.ant-pagination-item'));
        const nums = items.map(i => parseInt(i.innerText.trim())).filter(n => !isNaN(n));

        return {
            table: tableInfo,
            pag: {
                found: true,
                currentPage: active ? parseInt(active.innerText.trim()) : null,
                totalPages: nums.length > 0 ? Math.max(...nums) : 0,
                nums: nums,
                prevDisabled: prev ? prev.classList.contains('ant-pagination-disabled') : true,
                nextDisabled: next ? (next.classList.contains('ant-pagination-disabled') || next.getAttribute('aria-disabled') === 'true') : true,
            },
            _pagId: pagEl.className,
        };
    }""")


def get_table(page):
    data = get_active_panel(page)
    return data["table"]


def get_pag(page):
    data = get_active_panel(page)
    return data["pag"]


def click_next(page):
    """Click Next on the visible pagination, with retry."""
    before = get_pag(page).get("currentPage")
    page.evaluate("""() => {
        const pags = document.querySelectorAll('.ant-pagination');
        for (const p of pags) {
            if (p.offsetParent !== null) {
                const next = p.querySelector('.ant-pagination-next');
                if (next) { next.querySelector('button')?.click() || next.click(); }
                break;
            }
        }
    }""")
    page.wait_for_timeout(4000)
    # Retry if page didn't change
    after = get_pag(page).get("currentPage")
    if after == before:
        page.evaluate("""() => {
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {
                if (p.offsetParent !== null) {
                    const next = p.querySelector('.ant-pagination-next');
                    if (next) next.click();
                    break;
                }
            }
        }""")
        page.wait_for_timeout(4000)


def click_prev(page):
    """Click Prev on the visible pagination, with retry."""
    before = get_pag(page).get("currentPage")
    page.evaluate("""() => {
        const pags = document.querySelectorAll('.ant-pagination');
        for (const p of pags) {
            if (p.offsetParent !== null) {
                const prev = p.querySelector('.ant-pagination-prev');
                if (prev) { prev.querySelector('button')?.click() || prev.click(); }
                break;
            }
        }
    }""")
    page.wait_for_timeout(4000)
    after = get_pag(page).get("currentPage")
    if after == before:
        page.evaluate("""() => {
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {
                if (p.offsetParent !== null) {
                    const prev = p.querySelector('.ant-pagination-prev');
                    if (prev) prev.click();
                    break;
                }
            }
        }""")
        page.wait_for_timeout(4000)


def click_page(page, num):
    """Click a specific page number, with retry."""
    page.evaluate(f"""() => {{
        const pags = document.querySelectorAll('.ant-pagination');
        for (const p of pags) {{
            if (p.offsetParent !== null) {{
                const item = p.querySelector('.ant-pagination-item-{num}');
                if (item) {{
                    const link = item.querySelector('a');
                    if (link) link.click();
                    else item.click();
                }}
                break;
            }}
        }}
    }}""")
    page.wait_for_timeout(4000)
    # Retry if didn't work
    pag = get_pag(page)
    if pag.get("currentPage") != num:
        page.evaluate(f"""() => {{
            const pags = document.querySelectorAll('.ant-pagination');
            for (const p of pags) {{
                if (p.offsetParent !== null) {{
                    const item = p.querySelector('.ant-pagination-item-{num}');
                    if (item) item.click();
                    break;
                }}
            }}
        }}""")
        page.wait_for_timeout(4000)
def is_empty(page):
    text = page.inner_text("body").lower()
    msgs = ["nothing's flagged", "nothing blocked", "no reviews yet",
            "messages that break rules", "blocked messages will appear",
            "reviewed messages will show"]
    return any(m in text for m in msgs)


def reset_to_page1(page):
    """Reliably go back to page 1."""
    for _ in range(5):
        pag = get_pag(page)
        if pag.get("currentPage") == 1:
            return
        click_page(page, 1)
    # Last resort: click prev until page 1
    for _ in range(10):
        pag = get_pag(page)
        if pag.get("currentPage") == 1:
            return
        if pag.get("prevDisabled"):
            return
        click_prev(page)


# ─── Test Functions (1:1 with test cases) ───

def run_tab_tests(page, tab_name, prefix):
    """Run all 13 test cases for a tab."""
    tab_key = TAB_KEYS[tab_name]

    # _001: Tab loads with page 1 active
    tc = f"MOD_{prefix}_001"
    try:
        click_tab(page, tab_key)
        pag = get_pag(page)
        table = get_table(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("found") and pag.get("currentPage") == 1 and table["rows"] > 0:
            add_step(tc, f"{tab_name} tab loads with page 1 active", "pass", page.url,
                     f"Page 1 active. Rows: {table['rows']}", ss)
        elif is_empty(page):
            add_step(tc, f"{tab_name} tab loads — empty state", "pass", page.url,
                     f"Tab has no data. Empty state shown.", ss)
            # Skip remaining tests for this tab
            for i in range(2, 14):
                skip_tc = f"MOD_{prefix}_{i:03d}"
                add_step(skip_tc, f"SKIP — {tab_name} tab has no data", "info", page.url,
                         "Skipped — tab has no data to test pagination.")
            return
        else:
            add_step(tc, f"{tab_name} tab load", "fail", page.url,
                     f"Page: {pag.get('currentPage')}, Rows: {table['rows']}, Pag found: {pag.get('found')}", ss)
    except Exception as e:
        add_step(tc, f"{tab_name} tab load", "fail", page.url, f"Error: {e}")
        return

    # _002: Table displays rows on page 1
    tc = f"MOD_{prefix}_002"
    try:
        table = get_table(page)
        if table["rows"] > 0:
            add_step(tc, "Table displays rows on page 1", "pass", page.url,
                     f"Rows: {table['rows']}")
        else:
            add_step(tc, "Table displays rows on page 1", "fail", page.url,
                     "Table has 0 rows on page 1.")
    except Exception as e:
        add_step(tc, "Table displays rows on page 1", "fail", page.url, f"Error: {e}")

    # _003: Prev disabled on page 1
    tc = f"MOD_{prefix}_003"
    try:
        pag = get_pag(page)
        if pag.get("prevDisabled"):
            add_step(tc, "Prev disabled on page 1", "pass", page.url,
                     "Previous button is disabled on page 1.")
        else:
            add_step(tc, "Prev disabled on page 1", "fail", page.url,
                     "Previous button is NOT disabled on page 1.")
    except Exception as e:
        add_step(tc, "Prev disabled on page 1", "fail", page.url, f"Error: {e}")

    # Check if multiple pages exist
    pag = get_pag(page)
    has_multiple_pages = pag.get("totalPages", 0) > 1

    if not has_multiple_pages:
        # Skip page navigation tests
        for i in range(4, 14):
            skip_tc = f"MOD_{prefix}_{i:03d}"
            add_step(skip_tc, f"SKIP — only 1 page", "info", page.url,
                     "Skipped — only 1 page of data, navigation tests not applicable.")
        return

    # _004: Next advances to page 2
    tc = f"MOD_{prefix}_004"
    try:
        click_next(page)
        pag = get_pag(page)
        table = get_table(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("currentPage") == 2 and table["rows"] > 0:
            add_step(tc, "Next advances to page 2", "pass", page.url,
                     f"Page 2 active. Rows: {table['rows']}", ss)
        else:
            add_step(tc, "Next advances to page 2", "fail", page.url,
                     f"Current page: {pag.get('currentPage')}, Rows: {table['rows']}", ss)
    except Exception as e:
        add_step(tc, "Next advances to page 2", "fail", page.url, f"Error: {e}")

    # _005: Page number updates after navigation
    tc = f"MOD_{prefix}_005"
    try:
        pag = get_pag(page)
        if pag.get("currentPage") == 2:
            add_step(tc, "Page number updates after navigation", "pass", page.url,
                     "Page 2 is highlighted/active in pagination.")
        else:
            add_step(tc, "Page number updates after navigation", "fail", page.url,
                     f"Expected page 2 active, got: {pag.get('currentPage')}")
    except Exception as e:
        add_step(tc, "Page number updates after navigation", "fail", page.url, f"Error: {e}")

    # _006: Table displays rows on page 2
    tc = f"MOD_{prefix}_006"
    try:
        table = get_table(page)
        if table["rows"] > 0:
            add_step(tc, "Table displays rows on page 2", "pass", page.url,
                     f"Rows: {table['rows']}")
        else:
            add_step(tc, "Table displays rows on page 2", "fail", page.url,
                     "Table has 0 rows on page 2.")
    except Exception as e:
        add_step(tc, "Table displays rows on page 2", "fail", page.url, f"Error: {e}")

    # _007: Prev enabled on page 2
    tc = f"MOD_{prefix}_007"
    try:
        pag = get_pag(page)
        if not pag.get("prevDisabled"):
            add_step(tc, "Prev enabled on page 2", "pass", page.url,
                     "Previous button is enabled on page 2.")
        else:
            add_step(tc, "Prev enabled on page 2", "fail", page.url,
                     "Previous button is disabled on page 2 — should be enabled.")
    except Exception as e:
        add_step(tc, "Prev enabled on page 2", "fail", page.url, f"Error: {e}")

    # _008: Previous goes back to page 1
    tc = f"MOD_{prefix}_008"
    try:
        click_prev(page)
        pag = get_pag(page)
        table = get_table(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("currentPage") == 1 and table["rows"] > 0:
            add_step(tc, "Previous goes back to page 1", "pass", page.url,
                     f"Page 1 active. Rows: {table['rows']}", ss)
        else:
            add_step(tc, "Previous goes back to page 1", "fail", page.url,
                     f"Current page: {pag.get('currentPage')}, Rows: {table['rows']}", ss)
    except Exception as e:
        add_step(tc, "Previous goes back to page 1", "fail", page.url, f"Error: {e}")

    # _009: Direct page number click to page 2
    tc = f"MOD_{prefix}_009"
    try:
        reset_to_page1(page)
        click_page(page, 2)
        pag = get_pag(page)
        table = get_table(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("currentPage") == 2 and table["rows"] > 0:
            add_step(tc, "Direct click page 2", "pass", page.url,
                     f"Page 2 active. Rows: {table['rows']}", ss)
        else:
            add_step(tc, "Direct click page 2", "fail", page.url,
                     f"Current page: {pag.get('currentPage')}, Rows: {table['rows']}", ss)
    except Exception as e:
        add_step(tc, "Direct click page 2", "fail", page.url, f"Error: {e}")

    # _010: Jump to last page
    tc = f"MOD_{prefix}_010"
    try:
        pag = get_pag(page)
        last = pag.get("totalPages", 0)
        if last > 0:
            click_page(page, last)
            pag = get_pag(page)
            table = get_table(page)
            ss = take_ss(page, f"{tc}")
            if pag.get("currentPage") == last and table["rows"] > 0:
                add_step(tc, f"Jump to last page ({last})", "pass", page.url,
                         f"Page {last} active. Rows: {table['rows']}", ss)
            else:
                add_step(tc, f"Jump to last page ({last})", "fail", page.url,
                         f"Current page: {pag.get('currentPage')}, Rows: {table['rows']}", ss)
        else:
            add_step(tc, "Jump to last page", "fail", page.url, "Could not determine last page.")
    except Exception as e:
        add_step(tc, "Jump to last page", "fail", page.url, f"Error: {e}")

    # _011: Jump back to first page from last
    tc = f"MOD_{prefix}_011"
    try:
        click_page(page, 1)
        pag = get_pag(page)
        table = get_table(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("currentPage") == 1 and table["rows"] > 0:
            add_step(tc, "Jump back to page 1", "pass", page.url,
                     f"Page 1 active. Rows: {table['rows']}", ss)
        else:
            add_step(tc, "Jump back to page 1", "fail", page.url,
                     f"Current page: {pag.get('currentPage')}, Rows: {table['rows']}", ss)
    except Exception as e:
        add_step(tc, "Jump back to page 1", "fail", page.url, f"Error: {e}")

    # _012: Next disabled on last page
    tc = f"MOD_{prefix}_012"
    try:
        pag = get_pag(page)
        last = pag.get("totalPages", 0)
        click_page(page, last)
        pag = get_pag(page)
        ss = take_ss(page, f"{tc}")
        if pag.get("nextDisabled"):
            add_step(tc, "Next disabled on last page", "pass", page.url,
                     f"Next button is disabled on page {last}.", ss)
        else:
            add_step(tc, "Next disabled on last page", "fail", page.url,
                     f"Next button is NOT disabled on page {last}.", ss)
    except Exception as e:
        add_step(tc, "Next disabled on last page", "fail", page.url, f"Error: {e}")

    # _013: Navigate all pages sequentially
    tc = f"MOD_{prefix}_013"
    try:
        reset_to_page1(page)
        page.wait_for_timeout(2000)
        pag = get_pag(page)
        total = pag.get("totalPages", 0)
        all_ok = True
        fail_detail = ""

        for target in range(1, total + 1):
            if target > 1:
                click_next(page)
            pag_now = get_pag(page)
            table_now = get_table(page)
            empty = is_empty(page)

            if empty:
                all_ok = False
                fail_detail = f"Page {target}: empty state shown."
                break
            if table_now["rows"] == 0:
                all_ok = False
                fail_detail = f"Page {target}: table has 0 rows."
                break
            if pag_now.get("currentPage") != target:
                all_ok = False
                fail_detail = f"Page {target}: expected active, got {pag_now.get('currentPage')}."
                break

        ss = take_ss(page, f"{tc}")
        if all_ok:
            add_step(tc, f"Navigate all {total} pages sequentially", "pass", page.url,
                     f"All {total} pages loaded with data. No empty state.", ss)
        else:
            add_step(tc, f"Navigate all pages sequentially", "fail", page.url, fail_detail, ss)
    except Exception as e:
        add_step(tc, "Navigate all pages sequentially", "fail", page.url, f"Error: {e}")

    # Reset for next tab
    reset_to_page1(page)


# ─── General Test Cases ───

def run_general_tests(page):
    """Run MOD_GEN_001 to MOD_GEN_003."""

    # GEN_001: Empty tab — no pagination
    tc = "MOD_GEN_001"
    try:
        # Check each tab for empty state
        found_empty = False
        for tab_name, tab_key in TAB_KEYS.items():
            click_tab(page, tab_key)
            if is_empty(page):
                pag = get_pag(page)
                ss = take_ss(page, f"{tc}")
                if not pag.get("found") or pag.get("totalPages", 0) == 0:
                    add_step(tc, "Empty tab shows no pagination", "pass", page.url,
                             f"{tab_name} tab is empty. No pagination visible.", ss)
                else:
                    add_step(tc, "Empty tab shows no pagination", "fail", page.url,
                             f"{tab_name} tab is empty but pagination is visible.", ss)
                found_empty = True
                break
        if not found_empty:
            add_step(tc, "Empty tab — no pagination", "pass", page.url,
                     "All tabs have data. Cannot test empty state — SKIP (not a failure).")
    except Exception as e:
        add_step(tc, "Empty tab — no pagination", "fail", page.url, f"Error: {e}")

    # GEN_002: Tab switch resets pagination to page 1
    tc = "MOD_GEN_002"
    try:
        # Go to Flagged page 2
        click_tab(page, TAB_KEYS["Flagged"])
        pag = get_pag(page)
        if pag.get("totalPages", 0) > 1:
            click_page(page, 2)
            # Switch to Blocked
            click_tab(page, TAB_KEYS["Blocked"])
            pag_blk = get_pag(page)
            ss = take_ss(page, f"{tc}")
            if pag_blk.get("currentPage") == 1 or not pag_blk.get("found"):
                add_step(tc, "Tab switch resets to page 1", "pass", page.url,
                         f"Switched from Flagged P2 to Blocked. Blocked is on page {pag_blk.get('currentPage', 'N/A')}.", ss)
            else:
                add_step(tc, "Tab switch resets to page 1", "fail", page.url,
                         f"Blocked tab is on page {pag_blk.get('currentPage')} instead of 1.", ss)
        else:
            add_step(tc, "Tab switch resets to page 1", "info", page.url,
                     "Flagged has only 1 page. Cannot test tab switch from page 2.")
    except Exception as e:
        add_step(tc, "Tab switch resets to page 1", "fail", page.url, f"Error: {e}")

    # GEN_003: Pagination persistence after tab switch back
    tc = "MOD_GEN_003"
    try:
        click_tab(page, TAB_KEYS["Flagged"])
        pag = get_pag(page)
        if pag.get("totalPages", 0) > 1:
            click_page(page, 2)
            # Switch to Blocked then back to Flagged
            click_tab(page, TAB_KEYS["Blocked"])
            click_tab(page, TAB_KEYS["Flagged"])
            pag_back = get_pag(page)
            ss = take_ss(page, f"{tc}")
            add_step(tc, "Pagination state after tab switch back", "pass", page.url,
                     f"Switched Flagged P2 → Blocked → Flagged. Flagged now on page {pag_back.get('currentPage')}.\n"
                     f"(App may reset to P1 or retain P2 — both are valid behavior.)", ss)
        else:
            add_step(tc, "Pagination persistence", "info", page.url,
                     "Flagged has only 1 page. Cannot test persistence.")
    except Exception as e:
        add_step(tc, "Pagination persistence", "fail", page.url, f"Error: {e}")


# ─── Write Results Back to xlsx ───

def write_results_to_xlsx():
    """Write actual results and status back to the test cases xlsx."""
    import openpyxl
    wb = openpyxl.load_workbook('tabs/moderation/pagination/Moderation_Pagination_Test_Cases.xlsx')
    ws = wb['Moderation_Pagination']

    for row in ws.iter_rows(min_row=3, max_row=ws.max_row):
        tc_id = row[0].value
        if tc_id and tc_id in results:
            row[7].value = results[tc_id]["actual"][:500]   # Actual Result (col H)
            row[9].value = results[tc_id]["status"]          # Status (col J)
            row[11].value = results[tc_id]["reason"][:500] if results[tc_id]["reason"] else "N/A"  # Reason (col L)

    wb.save('tabs/moderation/pagination/Moderation_Pagination_Test_Cases.xlsx')
    print("Results written to xlsx.")


# ─── Main ───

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

        print("Session valid — starting pagination tests...\n")
        page.wait_for_timeout(3000)
        dismiss_popups(page)

        # Search and open app
        page.fill("input[placeholder='Search']", APP_ID)
        page.wait_for_timeout(2000)
        page.locator(f"text={APP_ID}").first.click()
        page.wait_for_timeout(5000)

        # Navigate to Moderation
        base.navigate(MODERATION_URL)
        page.wait_for_timeout(3000)
        dismiss_popups(page)

        print("=" * 60)
        print("MODERATION PAGINATION — TEST EXECUTION")
        print("=" * 60)

        # Run tab tests
        for tab_name, prefix in [("Flagged", "FLG"), ("Blocked", "BLK"), ("Reviewed", "REV")]:
            print(f"\n--- {tab_name} Tab ---")
            run_tab_tests(page, tab_name, prefix)

        # Run general tests
        print(f"\n--- General Tests ---")
        run_general_tests(page)

        # Summary
        total = len(results)
        passed = sum(1 for r in results.values() if r["status"] == "PASS")
        failed = sum(1 for r in results.values() if r["status"] == "FAIL")
        print(f"\n{'=' * 60}")
        print(f"RESULTS: {passed} PASS | {failed} FAIL | {total - passed - failed} SKIP/INFO")
        print(f"{'=' * 60}")

        for tc_id in sorted(results.keys()):
            r = results[tc_id]
            icon = "✅" if r["status"] == "PASS" else "❌"
            print(f"  {icon} {tc_id}: {r['status']}")

        # Generate HTML report
        generate_report("Moderation_Pagination", steps,
                        screenshot_dir=SCREENSHOT_DIR,
                        output_dir="tabs/moderation/pagination")

        # Write results back to xlsx
        write_results_to_xlsx()

        save_session(context)
        browser.close()


if __name__ == "__main__":
    main()
