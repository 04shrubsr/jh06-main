#JH-06 Energy Dashboard Project

## Description

The University of Glasgow campus has many buildings, and all of these buildings consume electricity and gas. Energy readings are recorded by meters around the various campuses and stored on different provider sites. This project stores and centralises energy data, and displays it on an interactive dashboard with user-friendly, filterable analytics.

Due to public data information laws, the energy consumption of Glasgow University has to be publicly reported, and anyone has a right to request specific energy information. Aggregating and analysing this data is one of the jobs of the University Estates team, who are the original intended customers benefitting from this work. Prior to this project, energy data would have to be manually downloaded in .csv format from many different provider sites which was a labour intensive process. Having no standardised way to compare the data meant it was very challenging to perform adequate analytics on such large datasets.

### Basic project workflow
![alt text](image.png)

This project consists of:
*   A **React frontend** to visualize energy consumption data.
*   A **Python backend** to serve data and handle automation.
*   A **PostgreSQL database** for data storage.
*   An **automation script** that retrieves energy data from daily emails using Microsoft's Graph API.
*   **Docker** for containerizing the application stack.
*   **GitLab CI/CD** for continuous integration and deployment.

## Getting Started

### Prerequisites

*   [Docker](https://www.docker.com/get-started) and [Docker Compose](https://docs.docker.com/compose/install/)
*   Git
*   A configured `config.cfg` file at the project root (using template laid out in `config.example.cfg`).
* A configured `env.creds` file in /backend folder (using template laid out in `env.example.creds`). This file contains user login information to the various provider sites.


## Installation

1.  Clone the repository:
    ```sh
    git clone https://stgit.dcs.gla.ac.uk/team-project-h/2025/jh06/jh06-main.git
    cd jh06-main
    ```
2.  Set up your configuration file:
    ```sh
    cp config.example.cfg config.cfg
    # Edit config.cfg with your Azure application details
    ```
3.  Run the application using Docker Compose:
    ```sh
    docker compose up --build
    ```

*   The frontend will be available at `http://localhost:5173`.
*   The backend will be available at `http://localhost:8000`.


## Usage

For more detailed setup instructions and useful commands, please refer to `docs/setup_guide.md`.

## Troubleshooting
Please see the [SETUP_GUIDE.md](docs/SETUP_GUIDE.md) for more detailed information.

## Known Issues 
* Data retrieval from Meterology needs to be accessed when running the program on University VPN (Cisco AnyConnect) ar eduroam. However, this breaks the data retrieval logic for the other providers, Trend and Invisible systems. In [run_all.py](backend/app/data_ingestion/run_all.py), Meterology data collection has been commented out.
* [read.py](backend/app/database/read.py) is the main file that standardises all energy data and inserts it into the Postgres database. This is scheudled to run every 30 minutes, and check for new files in the [files](backend/files) folder. This currently requires the program to be running continuously, and will need to be replaced by a Task Manager or Cron job if full autonomy is desired.
* There is likewise no automated scheduling for the email retrievals. This could be scheduled in the same way as above.
* Some meter data is displayed as a cumulative total from installation, meaning that to work out daily and hourly usage from these readings, additional functions will need to be defined in [read.py](backend/app/database/read.py)

## Next Steps

* Hosting the backend on a University server was discussed with the Estates team, as there is already server infrastructure in place. However due to various reasons this was not achieved, resulting in considerable wait times when uploading data to the database. Having the backend hosted will hopefully reduce wait times and resolve laggy display issues.

* An export button is to be added to the dashboard that allows the user to download the raw .csv logs.

## Library
Demonstration video found here: https://youtu.be/YdUjuF2CMos

![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
## Authors and Acknowledgment

* Finn McIntosh - 2884173m@student.gla.ac.uk
* Matthew Smith - 2855058s@student.gla.ac.uk
* Radha Sreeshyla - 2728214s@student.gla.ac.uk
* Brieuc Doucy - 2885025d@student.gla.ac.uk
* Daniel Chaudry-Parker - 2893815C@student.gla.ac.uk
