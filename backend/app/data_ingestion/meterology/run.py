from data_ingestion.meterology import buildings, fetch_data
meterology_buildings = buildings.meterology_buildings

def run(start_date, start_time, end_date, end_time, meterology_sites=meterology_buildings):
    for k,v in meterology_sites.items():
        fetch_data.retrieve_meterology_variable(k, meterology_sites, start_date, start_time, end_date, end_time)

if __name__ == "__main__":
    run("2026-01-06", "00:30", "2026-01-06", "10:00")