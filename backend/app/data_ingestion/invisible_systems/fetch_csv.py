import requests # type: ignore
import json
import csv
from pathlib import Path

BASE_URL = "https://live.invisible-systems.com"
EXPORT_PATH = "/ajax/sensor-data/"

def fetch_invisible_csv(jwt, map_id, start_iso, end_iso, outfile_path=Path("sensor-export.csv"), barsize="PT1H"):
    """Fetch raw CSV data from Invisible Systems using JWT."""
    params = {
        "mapIDs[]": map_id,
        "export": "true",
        "exportAppend": "false",
        "startDate": start_iso,
        "endDate": end_iso,
        "conversion": "unit",
        "barSize": barsize,
    }

    headers = {
        "Accept": "*/*",
        "X-Requested-With": "XMLHttpRequest",
    }

    session = requests.Session()
    session.headers.update(headers)
    session.cookies.set("jwt", jwt, domain="live.invisible-systems.com")

    url = BASE_URL + EXPORT_PATH
    print(f"Requesting CSV from: {url}")
    r = session.get(url, params=params, timeout=60)
    r.raise_for_status()

    outfile_path.write_bytes(r.content)
    return outfile_path


def clean_invisible_csv(raw_path, clean_path=Path("sensor-export-clean.csv")):
    """Parse raw JSON-lines CSV and output clean CSV."""
    with raw_path.open() as f:
        lines = f.readlines()

    data = [json.loads(line) for line in lines]

    with clean_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["mapID", "sensorID", "point", "recordDate", "value"])
        for entry in data:
            writer.writerow([
                entry["mapID"],
                entry["sensorID"],
                entry["point"],
                entry["record"]["recordDate"],
                entry["record"]["value"]
            ])

    print("CSV saved to:", clean_path.resolve())
    return clean_path
