import os
from playwright.sync_api import sync_playwright, TimeoutError
"""THIS SCRIPT TAKES MULTIPLE HOURS TO RUN - ONLY RUN IF NEW SITES HAVE BEEN ADDED.
IT IS GENERALLY BETTER TO UPDATE THE SITE LIST MANUALLY"""
LOGIN_URL = "https://mygateway.business.totalenergies.uk/#/login"
SITES_URL = "https://mygateway.business.totalenergies.uk/#/view/site-list"

def handle_request(request):
    global property_id, response_json
    if "graphql" in request.url:
        try:
            payload = request.post_data_json
            if payload.get("operationName") == "MPANsByProperty":
                property_id = payload["variables"]["propertyId"]
                if request.response():
                    response_json = request.response().json()
        except:
            pass

property_id = None
response_json = None
site_map = {}

def next_page(page):
    print(site_map)
    next_arrow = page.locator("li.page-item[title='next page'] > a.page-link")
    next_arrow.wait_for(state="visible", timeout=30000)
    next_arrow.click()
    page.wait_for_selector("table tbody tr", timeout=30000)
    page.wait_for_timeout(1000)

def go_to_sites(username, password, headless=False):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        # Login
        page.goto(LOGIN_URL)
        page.fill("input[name='username']", username)
        page.fill("input[name='password']", password)
        page.click("button.sign-in")
        page.wait_for_load_state("networkidle")

        page.goto(SITES_URL)
        page.on("request", handle_request)

        page_number = 1

        while True:  # page loop
            print(f"On page {page_number}")
            
            # Wait for table to load
            page.wait_for_selector("table tbody tr", timeout=20000)
            
            # Grab all rows fresh
            rows = page.locator("table tbody tr")
            print(rows)
            
            for row_index in range(10):
                try:
                    # Re-fetch rows each iteration to avoid stale elements
                    row = rows.nth(row_index)
                    
                    # Click the row
                    row.click()
                    page.wait_for_timeout(3000)  # wait for details to load
                    
                    # Scrape site name
                    site_name = page.locator("small:text('Site Name') + label.form-control-label").inner_text()

                    # Grab property ID, MPR, serial number
                    if response_json and response_json.get("data") and response_json["data"]["MPANsByProperty"]["content"]:
                        content = response_json["data"]["MPANsByProperty"]["content"][0]
                        prop_id = content.get("propertyId")
                        mpr = content["meterPoint"]["id"]
                        serial_number = None
                        if content["meterPoint"]["registers"]:
                            serial_number = content["meterPoint"]["registers"][0]["meter"]["serialNumber"]
                    else:
                        prop_id = None
                        mpr = None
                        serial_number = None

                    print((site_name, prop_id, mpr, serial_number))
                    if site_name and mpr and serial_number and prop_id:
                        site_map[(site_name, mpr, serial_number)] = prop_id

                    
                    # Go back to the table
                    page.go_back()
                    page.wait_for_selector("table tbody tr", timeout=20000)
                    page.wait_for_timeout(2000)
                except Exception:
                    break

            # Try to click next page
            try:
                next_page(page)
                page_number += 1
            except TimeoutError:
                print("No more pages, stopping.")
                break

        
        print(site_map)
        browser.close()

def get_remainder(username, password, headless=False):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        # Login
        page.goto(LOGIN_URL)
        page.fill("input[name='username']", username)
        page.fill("input[name='password']", password)
        page.click("button.sign-in")
        page.wait_for_load_state("networkidle")

        page.goto(SITES_URL)
        page.on("request", handle_request)

        page_number = 1
        for i in range(11):
            try:
                next_page(page)
                page_number += 1
            except TimeoutError:
                print("No more pages, stopping.")
                break
        
        while True:  # page loop
            print(f"On page {page_number}")
            
            # Wait for table to load
            page.wait_for_selector("table tbody tr", timeout=20000)
            
            # Grab all rows fresh
            rows = page.locator("table tbody tr")
            print(rows)
            
            for row_index in range(10):
                try:
                    # Re-fetch rows each iteration to avoid stale elements
                    row = rows.nth(row_index)
                    
                    # Click the row
                    row.click()
                    page.wait_for_timeout(3000)  # wait for details to load
                    
                    # Scrape site name
                    site_name = page.locator("small:text('Site Name') + label.form-control-label").inner_text()

                    # Grab property ID, MPR, serial number
                    if response_json and response_json.get("data") and response_json["data"]["MPANsByProperty"]["content"]:
                        content = response_json["data"]["MPANsByProperty"]["content"][0]
                        prop_id = content.get("propertyId")
                        mpr = content["meterPoint"]["id"]
                        serial_number = None
                        if content["meterPoint"]["registers"]:
                            serial_number = content["meterPoint"]["registers"][0]["meter"]["serialNumber"]
                    else:
                        prop_id = None
                        mpr = None
                        serial_number = None

                    print((site_name, prop_id, mpr, serial_number))
                    if site_name and mpr and serial_number and prop_id:
                        site_map[(site_name, mpr, serial_number)] = prop_id

                    
                    # Go back to the table
                    page.go_back()
                    page.wait_for_selector("table tbody tr", timeout=20000)
                    page.wait_for_timeout(2000)
                except Exception:
                    break

            # Try to click next page
            try:
                next_page(page)
                page_number += 1
            except TimeoutError:
                print("No more pages, stopping.")
                break

        print(site_map)
        browser.close()

if __name__ == "__main__":
    go_to_sites('energy-management@glasgow.ac.uk', 'Energy_Management_2026', headless=True)
    get_remainder('energy-management@glasgow.ac.uk', 'Energy_Management_2026', headless=True)