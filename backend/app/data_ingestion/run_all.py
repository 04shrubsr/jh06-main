"""
Runs all current data ingestion scripts. 
From /backend in terminal, run the following:
    python -m data_ingestion.run_all
This will run the main function below, fetching data from January 1st 2025.
This data should be sufficient for initial database population.
Ammendments can of course be made.
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.resolve()))
from datetime import datetime, timezone

from data_ingestion.invisible_systems.run import run as is_run
from data_ingestion.meterology.run import run as met_run
from data_ingestion.total.run import run as total_run

def get_end():
    return datetime.now(timezone.utc).isoformat()

def run_all(start_iso):
    end_iso = get_end()

    start_dt = datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
    end_dt   = datetime.fromisoformat(end_iso.replace("Z", "+00:00"))

    # --- Invisible Systems ---
    print("\n Fetching Invisible Systems data")
    is_run(start_dt, end_dt)

    # --- Meterology ---
    # print("\n Fetching Meterology data")
    # met_run(
    #     start_dt.date().isoformat(),    
    #     start_dt.time().replace(microsecond=0).isoformat(),
    #     end_dt.date().isoformat(),
    #     end_dt.time().replace(microsecond=0).isoformat()
    # )

    # --- Total ---
    #start format: "YYYY-MM-DD"
    #end format: "YYYY-MM-DDTHH:MM:SS"  
    print("\n Fetching Total Energies data")
    total_run(
        start_dt.replace(microsecond=0).isoformat(),
        end_dt.replace(microsecond=0).isoformat()
    )

    print("\n All data fetched successfully")

if __name__ == "__main__":
    run_all("2026-01-06T00:30:00Z")
