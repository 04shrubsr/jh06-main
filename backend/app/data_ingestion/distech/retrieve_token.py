from playwright.async_api import async_playwright # type: ignore
import asyncio

async def get_jms_token(username, password,headless=False):
    #Logs in via Playwright and returns the bearer token
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)

        context = await browser.new_context(
            ignore_https_errors=True
        )

        page = await context.new_page()

        await page.goto("https://172.22.56.20/login")
        #must submit before password field appears
        await page.fill("input[name='j_username']", username)
        await page.click("#login-submit")

        #now fill password
        await page.fill("input[id='password']", password)
        await page.click("#login-submit")    

        await page.wait_for_timeout(5000)

        cookies = await context.cookies()
        session_cookie = next(
            (c for c in cookies if c["name"] == "JSESSIONID"),
            None
        )

        if not session_cookie:
            raise Exception("JSESSIONID not found")

        return session_cookie["value"]
    
async def get_ihw_token(username, password, headless=False):
    #Logs in via Playwright and returns the bearer token
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)

        context = await browser.new_context(
            ignore_https_errors=True
        )

        page = await context.new_page()

        await page.goto("https://172.22.57.20/login")
        #must submit before password field appears
        await page.fill("input[name='j_username']", username)
        await page.click("#login-submit")

        #now fill password
        await page.fill("input[id='password']", password)
        await page.click("#login-submit")    

        await page.wait_for_timeout(5000)

        cookies = await context.cookies()
        session_cookie = next(
            (c for c in cookies if c["name"] == "JSESSIONID"),
            None
        )

        if not session_cookie:
            raise Exception("JSESSIONID not found")

        return session_cookie["value"]