from app.data_ingestion.invisible_systems import fetch_csv, get_jwt, IS_meters
from pathlib import Path
import os
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
print(ROOT_DIR)
load_dotenv(ROOT_DIR / ".env.creds")

BASE_DIR = Path(__file__).resolve().parents[3]
OUTPUT_DIR = BASE_DIR / "files" / "Invisible"
print(OUTPUT_DIR)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def run(start, end, meters=IS_meters.meters):
    jwt = get_jwt.get_invisible_jwt(os.getenv("INVISIBLE_USERNAME"), os.getenv("INVISIBLE_PASSWORD"))
    for building, meter_id in meters.items():
        safe_building = building[0].replace(" ", "_")
        outfile = OUTPUT_DIR / f"{safe_building}.csv"

        path = fetch_csv.fetch_invisible_csv(jwt, meter_id, start, end, outfile_path=outfile)
        fetch_csv.clean_invisible_csv(path, path)

if __name__ == "__main__":
    run("2025-03-06T00:30:00Z", "2025-07-06T10:00:00Z")