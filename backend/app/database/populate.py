from .database import SessionLocal, engine, Base
from . import models
import csv
import os

Base.metadata.create_all(bind=engine)

#AI generated example data to test
db = SessionLocal()

# Create campuses
main = models.Campus(id=0, name="Gilmorehill", location="West End")
residencies = models.Campus(id=1, name="Residencies", location="West End")
garscube = models.Campus(id=2, name="Garscube", location="Maryhill")
outliers = models.Campus(id=3, name="Outliers", location="Remote")

db.add_all([main, residencies, garscube, outliers])
db.commit()

# Create buildings
buildings = []
csv_data = []
with open("files/Building_Meter_Links.csv", mode ='r')as file:
    csvFile = csv.reader(file)
    for lines in csvFile:
        csv_data.append(lines)
    file.close()

print("-Buildings read")

for i in csv_data[1:]:
    if i[0] == "":
        break
    bId = i[0]
    bName = i[1]
    bSqft = i[6]

    if i[2] == "Gilmorehill":
        bCampus = main.id
    elif i[2] == "Residencies":
        bCampus = residencies.id
    elif i[2] == "Garscube":
        bCampus = garscube.id
    elif i[2] == "Outlying Areas":
        bCampus = outliers.id
    else:
        bCampus = None

    if int(i[10]) > 0 or int(i[11]) > 0:
        buildings.append(models.Building(id=bId, name=bName, campus_id=bCampus))

print("-CSV processed")

db.add_all(buildings)
db.commit()

print("-Buildings added")

# Create meters
meters = []
csv_data = []
with open("files/Meter_Links.csv", mode ='r')as file:
    csvFile = csv.reader(file)
    for lines in csvFile:
        csv_data.append(lines)
    file.close()

print("-Meters read")

for i in csv_data[1:]:
    if i[0] == "":
        break
    mId = i[0]
    mType = i[1]
    mLabel = i[3]
    bId = i[4]

    meters.append(models.Meter(id = mId, name = mLabel, meter_type=mType, building_id=bId))

print("-CSV processed")

db.add_all(meters)
db.commit()

print("-Meters added")

# Create test reading data
"""readings = []

for meter in db.query(models.Meter).all():
    # Example: 24 hourly readings for one day
    start_time = datetime(2025, 1, 20)
    for h in range(24):
        ts = start_time + timedelta(hours=h)
        val = round(uniform(10, 100), 2)  # random value
        readings.append(models.Reading(
            meter_id=meter.id,
            timestamp=ts,
            value=val,
            max=val + 5,
            min=val - 5,
            unit='kWh' if meter.meter_type == 'Electricity' else 'MJ'
        ))

<<<<<<< HEAD
db.add_all(readings)
db.commit()"""

db.close()
print("-Database population worked")
