import retrieve_token
import os
import jms_retrieval
import ihw_retrieval
from pathlib import Path
from dotenv import load_dotenv # type: ignore
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env.creds")

def run(start, end=None):
    """
    start format: "YYYY-MM-DDTHH:MM:SS.sssZ"
    end format: "YYYY-MM-DDTHH:MM:SS.sssZ" (optional)
    """
    #ihw_meters = ['PHE01_Energy', 'PHE02_Energy', 'DHWS1_Energy', 'DHWS2_Energy', 'CHW_Energy']
    ihw_meters = ['EM2_48_Main_Incomer_Energy']
    #jms_retrieval.retrieve_jms(os.getenv("JMS_USERNAME"), os.getenv("JMS_PASSWORD"))
    ihw_retrieval.retrieve_ihw(ihw_meters, start, os.getenv("IHW_USERNAME"), os.getenv("IHW_PASSWORD"), end)
    
if __name__ == "__main__":
    run("2025-01-23T12:15:00.001Z")