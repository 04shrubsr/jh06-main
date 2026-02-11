import asyncio
import requests
import urllib3
import json
import pandas as pd
from functools import reduce
from retrieve_token import get_ihw_token
from pathlib import Path
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
# Niagara URL encoder
def encode_niagara_url(path: str) -> str:
    replacements = {':': '$3a', '/': '$2f', ' ': '$2420', '=': '$3d', '?': '$3f'}
    for k, v in replacements.items():
        path = path.replace(k, v)
    return path

# Function to fetch and combine meters
def retrieve_ihw(meters, start_time, username, password,end_time=None):
    """
    meters: list of strings like 'PHE01_Energy'
    start_time: ISO format string 'YYYY-MM-DDTHH:MM:SS.sssZ'
    end_time: optional ISO format string for end
    """
    jsession_id = asyncio.run(get_ihw_token(username, password))
    cookies = {
    "niagara_userid": "Lyall",
    "JSESSIONID": jsession_id
    }   
    dfs = []

    for meter in meters:
        # Build readable endpoint with optional end time
        if meter in ['PHE01_Energy', 'PHE02_Energy', 'DHWS1_Energy', 'DHWS2_Energy', 'CHW_Energy']:
            endpoint = f'history:/IHW_MCP1_1/{meter} Energy Trend Log?start={start_time}'
        else:
            endpoint = f'history:/IHW_MCP3_2/{meter} Trend Log?start={start_time}'

        if end_time:
            endpoint += f'&end={end_time}'

        # Encode and fetch
        url = f'https://172.22.57.20/webChart/query/data/{encode_niagara_url(endpoint)}'
        r = requests.get(url, cookies=cookies, verify=False)
        
        # Parse line-delimited JSON
        data = [json.loads(line) for line in r.text.strip().splitlines()]
        df = pd.DataFrame(data)[['t', 'v']]  # ✅ keep only timestamp and value
        df.rename(columns={'v': meter}, inplace=True)
        out_name = f"{meter}.csv"
        df.to_csv(out_name, index=False)
        print(f"Saved {out_name}")





