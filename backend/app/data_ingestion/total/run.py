"""
This scripts grabs the meter readings for 240 sites from Total Energies
and saves them as CSV files in the site-data/ directory.
"""

import os
from data_ingestion.total import data_retrieval, total_sites
from pathlib import Path
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

sites = total_sites.sites

def run(start, end):
    #start format: "YYYY-MM-DD"
    #end format: "YYYY-MM-DDTHH:MM:SS"  
    BASE_DIR = Path(__file__).resolve().parents[3]
    OUTPUT_DIR = BASE_DIR / "files" / "Total"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    username = os.getenv("TOTAL_USERNAME")
    password = os.getenv("TOTAL_PASSWORD")

    headers = data_retrieval.build_headers(username, password)
    query = data_retrieval.build_query()

    for k,v in sites.items():
        property_id = v
        site_name = k[0]
        site_name = site_name.replace("/", "-")

        print(f"Fetching readings for property ID: {property_id}")
        all_readings = data_retrieval.fetch_all_readings(property_id, headers, query, start, end)

        output_file = OUTPUT_DIR / f"{site_name}.csv"
        data_retrieval.write_reads_to_csv(all_readings, output_file)
        print(f"Finished writing readings for property ID: {property_id}\n")

if __name__ == "__main__":
    run("2025-01-06", "2026-01-06T23:59:59")