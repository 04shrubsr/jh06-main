"""
This script logs into the Dataserve website and directly downloads the energy readings for 26 meters.
"""

import asyncio
import os
import pandas as pd
from playwright.async_api import async_playwright
from pathlib import Path
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

URL = "https://sp.meterpower.co.uk/DataDownload.aspx"
TARGET_DOMAIN = "sp.meterpower.co.uk"

async def fetch_readings(group, username, password, fromDate, toDate):
    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto(URL)

        # login
        await page.fill("input[name='txtUserID']", username)
        await page.fill("input[name='txtPassword']", password)
        await page.fill("input[name='txtGroup']", group)
        await page.click("input[type='submit']")
        await page.wait_for_load_state("networkidle")
        
        await page.goto(URL)


        # select checkboxes/dropdowns 
        await page.check("input[name='ctl00$BodyPlaceHolder$chkElec']")
        await page.check("input[name='ctl00$BodyPlaceHolder$chkWater']")
        await page.check("input[name='ctl00$BodyPlaceHolder$chkGas']")
        await page.check("input[name='ctl00$BodyPlaceHolder$chkInterval']")
        await page.check("input[name='ctl00$BodyPlaceHolder$chkSelectAllMpan']")
        await page.fill("input[name='ctl00$BodyPlaceHolder$txtFrom']", fromDate)
        await page.fill("input[name='ctl00$BodyPlaceHolder$txtTo']", toDate)

        # run report and download
        await page.click("input[name='ctl00$BodyPlaceHolder$btnRun']")
        download_button = "input[name='ctl00$BodyPlaceHolder$Downloads1$ListView1$ctrl0$DownloadProgress1$btnDownload']"
        await page.wait_for_selector(download_button, timeout = 600000)

        async with page.expect_download() as download_info:
            await page.click(download_button) 

        download = await download_info.value

        output_dir = Path("data")
        output_dir.mkdir(exist_ok=True)

        file_path = output_dir / download.suggested_filename
        await download.save_as(file_path)

        print(f"Saved to: {file_path}")

        df = pd.read_csv(file_path)
        return df

if __name__ == "__main__":
    df = asyncio.run(fetch_readings("22/01/2026", "22/01/2026"))
    print(df)