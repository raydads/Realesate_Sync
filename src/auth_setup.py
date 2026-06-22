"""
Run once per platform to capture a logged-in session:

    python -m src.auth_setup boxdice
    python -m src.auth_setup leadingagents

Opens a real browser, you log in by hand (handles 2FA/captcha fine since
it's a real human doing it), press Enter back in the terminal, and the
session cookies get saved to disk for every future run to reuse.
"""
import sys
from playwright.sync_api import sync_playwright

from config.settings import (
    BOXDICE_LOGIN_URL, LEADINGAGENTS_LOGIN_URL,
    BOXDICE_STATE_FILE, LEADINGAGENTS_STATE_FILE,
)

TARGETS = {
    "boxdice": (BOXDICE_LOGIN_URL, BOXDICE_STATE_FILE),
    "leadingagents": (LEADINGAGENTS_LOGIN_URL, LEADINGAGENTS_STATE_FILE),
}


def capture_session(platform: str):
    url, state_file = TARGETS[platform]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto(url)
        input(f"\nLog into {platform} in the browser window, then press Enter here...\n")
        context.storage_state(path=str(state_file))
        browser.close()
    print(f"Saved session -> {state_file}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in TARGETS:
        print("Usage: python -m src.auth_setup [boxdice|leadingagents]")
        sys.exit(1)
    capture_session(sys.argv[1])
