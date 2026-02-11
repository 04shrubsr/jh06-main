from playwright.sync_api import sync_playwright # type: ignore
import os
from pathlib import Path


def get_mbs_token(email, password, headless=True):
    """Logs in via Playwright and returns the bearer token."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://mbs.business-stream.co.uk/mbs")
        page.fill("input[name='email']", email)
        page.fill("input[name='password']", password)

        token_data = {}

        def capture_route(route, request):
            if "token" in request.url and request.method == "POST":
                response = route.continue_()
                try:
                    body = request.response().json()
                    token_data.update(body)
                except Exception as e:
                    print("Error parsing token response:", e)
            else:
                route.continue_()

        page.route("**/*", capture_route)
        page.click("button[type='submit']")
        page.wait_for_timeout(5000)

        browser.close()

        if "access_token" not in token_data:
            raise Exception("Failed to retrieve access_token")

        return token_data["access_token"]
