import requests
import csv
from data_ingestion.total import get_token

GRAPHQL_URL = "https://mygateway.business.totalenergies.uk/graphql"
START_DATE = "2025-01-06"
END_DATE = "2026-01-06T23:59:59"
PAGE_SIZE = 100
OUTPUT_FILE = "total_gas_reads.csv"


def build_headers(username, password):
    bearer_token = get_token.get_total_token(username, password)
    return {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }

def build_query():
    return """
    query ReadingByProperty(
        $pageNumber: Int,
        $pageSize: Int,
        $sort: SortInput,
        $where: String,
        $propertyId: String
    ) {
      ReadingByProperty(
        page: { pageNumber: $pageNumber, pageSize: $pageSize, sort: $sort },
        spec: { where: $where },
        propertyId: $propertyId
      ) {
        content {
          id
          date
          value
          type
          uploadMethod
          register {
            meter {
              serialNumber
            }
          }
        }
        totalPages
      }
    }
    """

def fetch_page(page_number, property_id, headers, query, start_date=START_DATE, end_date=END_DATE):
    variables = {
        "pageNumber": page_number,
        "pageSize": PAGE_SIZE,
        "propertyId": property_id,
        "sort": {
            "orders": [{"property": "date", "direction": "desc"}]
        },
        "where": f"(type!=AMR and id!=*Prev);((date>={start_date};date<={end_date}))"
    }

    response = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": variables},
        headers=headers
    )
    response.raise_for_status()

    return response.json()["data"]["ReadingByProperty"]

def fetch_all_readings(property_id, headers, query, start_date=START_DATE, end_date=END_DATE):

    all_reads = []
    page_number = 0

    while True:
        print(f"Fetching page {page_number}...")
        page_data = fetch_page(
            page_number,
            property_id,
            headers,
            query,
            start_date=start_date,
            end_date=end_date
        )

        all_reads.extend(page_data["content"])

        if page_number + 1 >= page_data["totalPages"]:
            break

        page_number += 1

    return all_reads


def write_reads_to_csv(reads, output_file):
    with open(output_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Read Date",
            "Meter Serial Number",
            "Read",
            "Read Type",
            "Source"
        ])

        for read in reads:
            writer.writerow([
                read["date"],
                read["register"]["meter"]["serialNumber"],
                read["value"],
                read["type"],
                read["uploadMethod"]
            ])

