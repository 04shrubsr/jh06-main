from playwright.sync_api import sync_playwright # type: ignore
import os
from dotenv import load_dotenv # type: ignore
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

LOGIN_URL = "https://live.invisible-systems.com/login"

def get_invisible_jwt(username, password, headless=True):
    print("DEBUG username:", username)
    print("DEBUG password set:", password is not None)
    """Login to Invisible Systems and return JWT cookie value."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(LOGIN_URL)

        page.fill("input#username", username)
        page.fill("input#password", password)
        page.click("button[type='submit']")

        page.wait_for_load_state("networkidle")

        cookies = page.context.cookies()
        jwt_cookie = next((c for c in cookies if c['name'] == 'jwt'), None)

        if not jwt_cookie:
            raise SystemExit("JWT cookie not found! Check login selectors.")

        jwt = jwt_cookie['value']

        browser.close()
        return jwt