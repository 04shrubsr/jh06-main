from playwright.sync_api import sync_playwright  # type: ignore



def get_total_token(username, password, headless=True):
    token_data = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        def capture_request(request):
            auth = request.headers.get("authorization")
            if auth and auth.startswith("Bearer"):
                token_data["access_token"] = auth.split(" ")[1]

        page.on("request", capture_request)

        page.goto("https://mygateway.business.totalenergies.uk/#/login")
        page.fill("input[name='username']", username)
        page.fill("input[name='password']", password)
        page.click("button.sign-in")

        for _ in range(20):
            if "access_token" in token_data:
                break
            page.wait_for_timeout(500)

        browser.close()

    if "access_token" not in token_data:
        raise RuntimeError("Failed to retrieve access token")

    return token_data["access_token"]

