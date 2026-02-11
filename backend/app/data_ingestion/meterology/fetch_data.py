import requests, json, csv # type: ignore
from pathlib import Path
from data_ingestion.meterology import buildings
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[3]
OUTPUT_DIR = BASE_DIR / "files" / "Meterology"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

meterology_buildings = buildings.meterology_buildings
METEROLOGY_URL = "https://meterology.estates.gla.ac.uk/profiles/customtimeprofile.aspx/GetProfile"

def fetch_meterology_response(meter_id, start_date, start_time, end_date, end_time):
    payload = {
        "meterID": meter_id,
        "startDateISO": start_date,
        "startTime24Hr": start_time,
        "endDateISO": end_date,
        "endTime24Hr": end_time
    }

    headers = {
        "Content-Type": "application/json; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01"
    }

    response = requests.post(METEROLOGY_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()

def parse_meterology_data(raw_json):
    inner = json.loads(raw_json["d"])
    data_points = inner.get("data", [])

    if not data_points:
        return []

    return [
        (pt["x"], pt.get("y"))
        for pt in data_points
    ]

def write_meterology_csv(building, start_date, end_date, readings, output_dir=Path(".")):
    safe_building = building.replace(" ", "_")
    meter_id = meterology_buildings[building]
    outfile = OUTPUT_DIR / f"meterology_{safe_building}.csv"

    with outfile.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["datetime", "value"])
        for timestamp, value in readings:
            writer.writerow([timestamp, value if value is not None else ""])

    print(f"CSV saved to:", outfile.resolve())
    return outfile

def retrieve_meterology_variable(building, buildings, start_date, start_time, end_date, end_time):
    meter_id = buildings.get(building)
    if not meter_id:
        raise ValueError(f"Unknown building: {building}")

    raw_json = fetch_meterology_response(
        meter_id,
        start_date,
        start_time,
        end_date,
        end_time
    )

    readings = parse_meterology_data(raw_json)
    if not readings:
        print(f"No data returned for {building}")
        return None


    return write_meterology_csv(building, start_date, end_date, readings)
