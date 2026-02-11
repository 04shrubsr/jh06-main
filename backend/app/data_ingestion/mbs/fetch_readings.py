import os
import requests # type: ignore
import csv
from pathlib import Path
import get_token
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

def fetch_mbs_readings(token):
    """Fetch readings from Business Stream and save to CSV."""
    url = "https://mbs.business-stream.co.uk/api/sites/3021564/meters/2303755411/2400782141/readings?year=2025"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    print("Fetching data from Business Stream...")
    r = requests.get(url, headers=headers)
    r.raise_for_status()

    data = r.json()
    if not isinstance(data, list):
        raise SystemExit(f"Unexpected response format: {data}")

    outfile = Path("business_stream_data_2025.csv")
    with outfile.open("w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["date", "reading", "readingType", "meterId"])
        for entry in data:
            writer.writerow([
                entry.get("date"),
                entry.get("reading"),
                entry.get("readingType"),
                entry.get("meterId")
            ])

    print(f"Saved {len(data)} readings → {outfile.resolve()}")

if __name__ == "__main__":
    password = os.getenv("MBS_PASSWORD")
    username = os.getenv("MBS_USERNAME")
    token = get_token.get_mbs_token(username, password, headless=False)
    fetch_mbs_readings(token)