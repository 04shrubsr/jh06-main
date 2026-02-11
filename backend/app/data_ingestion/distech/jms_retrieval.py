import requests # type: ignore
import asyncio
import retrieve_token
from pathlib import Path

def retrieve_jms(username, password):
    # Disable HTTPS warnings
    requests.packages.urllib3.disable_warnings()

    host = "https://172.22.56.20"

    jsessionid = asyncio.run(retrieve_token.get_jms_token(username, password, headless=False))
    cookies = {"JSESSIONID": jsessionid}

    # User-Agent
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    # Files to download
    files = {
        "Heat_Meters.csv": "/ord/file:^Meter%20CSV%20Files/Heat_Meters.csv",
        "Main_Electric_Meters.csv": "/ord/file:^Meter%20CSV%20Files/Main_Electric_Meters.csv"
    }

    for fname, path in files.items():
        url = host + path
        print(f"Downloading {fname} from {url}")
        response = requests.get(url, cookies=cookies, headers=headers, verify=False)
        if response.status_code == 200:
            with open(fname, "wb") as f:
                f.write(response.content)
            print(f"Saved: {fname}")
        else:
            print(f"Failed to download {fname}, status: {response.status_code}")
