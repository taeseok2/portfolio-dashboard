"""Open the hosted dashboard in a headless browser, wake it if Streamlit put it to sleep,
and fail if the dashboard does not render. Run on a schedule by .github/workflows/keep_awake.yml.
"""

import os
import sys
import time

from playwright.sync_api import sync_playwright

APP_URL = os.environ.get("APP_URL", "https://taeseok-portfolio.streamlit.app/")
READY_TEXT = "Portfolio Dashboard"
WAKE_BUTTON = "Yes, get this app back up!"
TIMEOUT_S = 300


def dashboard_rendered(page) -> bool:
    """The app runs inside an iframe on streamlit.app, so check every frame."""
    for frame in page.frames:
        try:
            if frame.get_by_text(READY_TEXT).count() > 0:
                return True
        except Exception:
            continue
    return False


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(APP_URL, wait_until="domcontentloaded", timeout=60_000)

        woke = False
        deadline = time.time() + TIMEOUT_S
        while time.time() < deadline:
            wake = page.get_by_role("button", name=WAKE_BUTTON)
            if not woke and wake.count() > 0:
                print("App was asleep, clicking wake button")
                wake.first.click()
                woke = True
            if dashboard_rendered(page):
                print(f"Dashboard rendered ({'after wake' if woke else 'already awake'})")
                browser.close()
                return 0
            time.sleep(5)

        page.screenshot(path="keep_awake_failure.png", full_page=True)
        browser.close()
    print(f"Dashboard did not render within {TIMEOUT_S}s: {APP_URL}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
