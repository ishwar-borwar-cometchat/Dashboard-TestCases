# Requirements

## Technical Stack

- **Language:** Python
- **Framework:** Playwright (sync API)
- **Browser:** Chromium (headed mode)
- **Python Version:** 3.9+

## Project Structure (POM - Page Object Model)

```
├── pages/
│   ├── base_page.py          # Common methods (navigate, screenshot, inspect)
│   ├── signup_page.py         # Signup page locators + actions
│   └── login_page.py          # (future) Login page locators + actions
├── utils/
│   └── config.py              # Config (URLs, timeouts, browser settings)
├── screenshots/               # Auto-generated screenshots
├── main.py                    # Entry point
├── Requirement.md
```

## How to Run

```bash
pip install playwright
playwright install
python3 main.py <URL> <EMAIL>
```

**Example:**
```bash
python3 main.py "https://app.cometchat.com/app/<APP_ID>/roles" "your@email.com"
```

---

## Requirement 1: Access the CometChat Dashboard URL

**URL:** Dynamic — passed as a command-line argument

**Acceptance Criteria:**
- URL is passed as a command-line argument (dynamic, not hardcoded)
- Open the target URL in a visible browser using Playwright
- Detect which page is loaded (URL, title)
- Capture a full-page screenshot
- Extract and print all visible page elements (buttons, links, inputs, headings, forms)
- Handle any redirects (e.g., login page)
- Keep the browser open for manual inspection

**Status:** Done

---

## Requirement 2: Moderation — Pagination Testing

**URL:** `https://appnew.cometchat.com/app/<APP_ID>/moderation/flagged-messages`

**Acceptance Criteria:**

1. Check pagination is working properly under all 3 tabs:
   - Flagged
   - Blocked
   - Reviewed
2. For each tab:
   - Verify pagination controls are visible (next, previous, page numbers)
   - Click through pages and verify content changes
   - Verify page count / item count updates correctly
   - Check first page, last page, and middle page navigation
3. Pagination with filters — *(to be done later)*

**Status:** In Progress

---

## Requirement 3: *(To be defined)*

---
