from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv


#code to get url of db thats in .env i think

# Load .env two levels up from this file. This has been added to fit with new project structure
# Ensures that the path of to .env file is specifically set to two levels up from this file 
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
dotenv_path = os.path.join(base_dir, ".env")
load_dotenv(dotenv_path)
DATABASE_URL = os.getenv("DATABASE_URL")

#connects to postgres db
engine = create_engine(DATABASE_URL)

#Used to open database sessions in scripts
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#Parent class that all the models inherit from
Base=declarative_base()
