from datetime import datetime, time, timezone
from .database import SessionLocal
import time
from . import models
import time
import threading
import os
import csv

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "files/"))

db = SessionLocal()


def process_trend_files():
    
    Trend_files = os.path.join(base_dir, "Trend/")
    csv_data = []
    date_con = {
        "Jan": "01",
        "Feb": "02",
        "Mar": "03",
        "Apr": "04",
        "May": "05",
        "Jun": "06",
        "Jul": "07",
        "Aug": "08",
        "Sep": "09",
        "Oct": "10",
        "Nov": "11",
        "Dec": "12"
    }
    
    for i in os.listdir(Trend_files):
        with open(Trend_files + i, mode ='r', encoding="utf-8-sig") as file:
            csvFile = csv.reader(file)

            for line in csvFile:
                if line!="":
                    csv_data.append(line)

            # csv_data = csv_data[1:]  # skip first line (header)
            file.close()
            os.remove(Trend_files + i) 
        
        meter = db.query(models.Meter).filter_by(name=i[:-4]).first()

        for j in csv_data[1:]:
            if len(j) > 0:
                time_data = j[0].split(" ")
                voltage = j[1]
                date = time_data[0].split("-")
                time = time_data[1].split(":")

                if meter.id == 2 or meter.id == 9 or meter.id == 16 or meter.id == 18 or meter.id == 21 or meter.id == 43 or meter.id == 63 or meter.id == 64 or meter.id == 65 or meter.id == 66:
                    voltage = float(voltage)/10 #Conversion required

                #Needs to account for BST but I am NOT doing that right now

                if time_data[2] == "PM" and time[0] != "12":
                    time[0] = str(int(time[0]) + 12)
                
                old = db.query(models.Reading).filter_by(timestamp=datetime(int("20" + date[2]), int(date_con[date[1]]), int(date[0]), int(time[0]), int(time[1]))).first()
                if not old:
                    reading = models.Reading(meter_id=meter.id, timestamp=datetime(int("20" + date[2]), int(date_con[date[1]]), int(date[0]), int(time[0]), int(time[1])), value=float(voltage), unit="kWh")
                    db.add(reading)
                    db.commit()
        print(i[:-4] + " added")


def process_bms_files():
    
    BMS_files = os.path.join(base_dir, "BMS/")
    csv_data = []
    date_con = {
        "Jan": "01",
        "Feb": "02",
        "Mar": "03",
        "Apr": "04",
        "May": "05",
        "Jun": "06",
        "Jul": "07",
        "Aug": "08",
        "Sep": "09",
        "Oct": "10",
        "Nov": "11",
        "Dec": "12"
    }
    
    for i in os.listdir(BMS_files):
        with open(BMS_files + i, mode ='r', encoding="utf-8-sig") as file:
            csvFile = csv.reader(file)

            for line in csvFile:
                if line!="":
                    csv_data.append(line)

            # csv_data = csv_data[1:]  # skip first line (header)
            file.close()
            os.remove(BMS_files + i) 

        meters = []

        for j in csv_data[0][1:]:
            if len(j.split(" ")) > 1:
                s = " "
                name = s.join(j.split(" ")[:-1]).strip()
            else:
                name = j.strip()

            meter = db.query(models.Meter).filter_by(name=name).first()

            if meter is None:  #error with mapping from meter links to meter data-known issue
                print('Meter not found:', name)
                continue
            meters.append(meter)

        for j in csv_data[1:]:
            if len(j) > 0 and j[0].lower() != "timestamp":
                time_data = j[0].split(" ")
                date = time_data[0].split("-")
                time = time_data[1].split(":")

                if time_data[2] == "PM" and time[0] != "12":
                    time[0] = str(int(time[0]) + 12)

                for k in range(1, len(j)-1):
                    
                    if j[k] != "nan":
                        voltage = float(j[k])
                        if meters[k].id == 2 or meters[k].id == 9 or meters[k].id == 16 or meters[k].id == 18 or meters[k].id == 21 or meters[k].id == 43 or meters[k].id == 63 or meters[k].id == 64 or meters[k].id == 65 or meters[k].id == 66:
                            voltage = float(voltage)/10 #Conversion required
                    
                        old = db.query(models.Reading).filter_by(timestamp=datetime(int("20" + date[2]), int(date_con[date[1]]), int(date[0]), int(time[0]), int(time[1]))).first()
                        if not old: 
                            reading = models.Reading(meter_id=meter.id, timestamp=datetime(int("20" + date[2]), int(date_con[date[1]]), int(date[0]), int(time[0]), int(time[1])), value=float(voltage), unit="kWh")
                            db.add(reading)
                            db.commit()
        print(i[:-4] + " added")

def process_invisible_files():

    Invisible_files = os.path.join(base_dir, "Invisible/")

    for i in os.listdir(Invisible_files):
        csv_data = [] # Reset per file
        with open(Invisible_files + i, mode ='r', encoding="utf-8-sig")as file:
            csvFile = csv.reader(file)

            for lines in csvFile:
                csv_data.append(lines)

            file.close()
            os.remove(Invisible_files + i) 

        name = " ".join(i.split("_"))
        name = name.removesuffix(".csv") 
        name = name.split("-")[0]           # remove dash suffix
        name = name.strip()
        
        meter = db.query(models.Meter).filter_by(name=name).first()
        if meter is None:
            print('Meter not found:', name)
            continue
        
        inserted = 0

        for j in csv_data[1:]:
            timestamp = datetime.fromisoformat(j[3])
            timestamp = timestamp.astimezone(timezone.utc).replace(tzinfo=None)

            value = float(j[4])

            old = (
                db.query(models.Reading)
                .filter_by(meter_id=meter.id, timestamp=timestamp)
                .first()
            )

            if not old:
                reading = models.Reading(
                    meter_id=meter.id,
                    timestamp=timestamp,
                    value=value,
                    unit="MWh"
                )
                db.add(reading)
                inserted += 1
            
        db.commit()
        print(f"{i}: {inserted} readings inserted")

        

def process_meterology_files():
    Meterology_files = os.path.join(base_dir, "Meterology")
    csv_data = []

    for i in os.listdir(Meterology_files):
        with open(Meterology_files + i, mode ='r')as file:
            csvFile = csv.reader(file)

            for lines in csvFile:
                csv_data.append(lines)

            file.close()
            os.remove(Meterology_files + i) 

        s = " "
        name = s.join(i.split("_")[1:])[:-4]
        meter = db.query(models.Meter).filter_by(name=name).first()

        if meter is None:
                    print('Meter not found:', name)
                    continue
        
        for j in csv_data[1:]:
            if len(j) > 0 and j[3].lower() != "recorddate":
                date = j[0].split("/")
                time = j[1].split(":")
                voltage = j[2]

                old = db.query(models.Reading).filter_by(timestamp=datetime(int(date[2]), int(date[1]), int(date[0]), int(time[0]), int(time[1]))).first()
                if not old:
                    reading = models.Reading(meter_id=meter.id, timestamp=datetime(int(date[2]), int(date[1]), int(date[0]), int(time[0]), int(time[1])), value=float(voltage), unit="kWh")
                    db.add(reading)
                    db.commit()
                    print(i[:-4] + " added")

def process_total_files():
    Total_files = os.path.join(base_dir, "Total/")
    csv_data = []

    for i in os.listdir(Total_files):
        with open(Total_files + i, mode ='r', encoding="utf-8-sig")as file:
            csvFile = csv.reader(file)

            for lines in csvFile:
                csv_data.append(lines)

            file.close()
            os.remove(Total_files + i) 

        name = " ".join(i.split("_"))
        name = name.removesuffix(".csv") 
        name = name.split("-")[0]           # remove dash suffix
        name = name.strip()
        meter = db.query(models.Meter).filter_by(name=name.lower()).first()

        if meter is None:
                    print('Meter not found:', name)
                    continue
        
        for j in csv_data[1:]:
            if len(j) > 0 and j[0].lower() != "read date":
                if j[4] == "Actual":
                    date = j[0].split("/")
                    voltage = j[3]
                    
                    old = db.query(models.Reading).filter_by(timestamp=datetime(int(date[2]), int(date[1]), int(date[0]))).first()
                    if not old:
                        reading = models.Reading(meter_id=meter.id, timestamp=datetime(int(date[2]), int(date[1]), int(date[0])), value=float(voltage), unit="kWh")
                        db.add(reading)
                        db.commit()
                        print(i[:-4] + " added")

def check_all_files():
    try:
        # process_trend_files()
        process_bms_files()
        process_invisible_files()
        # process_meterology_files()
        process_total_files()
    except IndexError:
        check_all_files()
    time.sleep(60*30)
check_all_files()

def check_files():
    file_thread = threading.Thread(target=check_all_files)
    file_thread.start()

# process_trend_files()
