from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from .models import Campus, Building, Meter, Reading

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done.")

def populate_test_data():
    db = SessionLocal()
    
    # 1. Clear existing data (Be careful: only use this for local testing!)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    try:
        # 2. Add Campuses (Integer IDs as per your model)
        main_campus = Campus(name="Gilmorehill", location="West End")
        garscube_campus = Campus(name="Garscube", location="Bearsden")
        db.add_all([main_campus, garscube_campus])
        db.commit() # Commit to generate Campus IDs

        # 3. Add Buildings (String IDs to handle 'W25', '173' etc.)
        buildings = [
            Building(id="173", name="James McCune Smith", campus_id=main_campus.id, address="University Ave"),
            Building(id="W25", name="Mazumdar-Shaw ARC", campus_id=main_campus.id, address="St Mungo's Dr"),
            Building(id="326", name="University Library", campus_id=main_campus.id, address="Hillhead St")
        ]
        db.add_all(buildings)
        db.commit()

        

        # 4. Create Meters (One Elec, One Gas per building)
        meters = []
        for b in buildings:
            # Electricity Meter
            elec_meter = Meter(id=f"M-E-{b.id}", name="Main Electric", meter_type="Electric", building_id=b.id)
            # Gas Meter
            gas_meter = Meter(id=f"M-G-{b.id}", name="Boiler Gas", meter_type="Heat", building_id=b.id)
            
            meters.extend([elec_meter, gas_meter])

        db.add_all(meters)
        db.commit()

        # 5. Generate Time-Series Readings (30 Days)
        print("Generating readings for Elec and Gas...")
        start_time = datetime.now() - timedelta(days=30)
        all_readings = []

        for meter in meters:
            for i in range(720): # 30 days * 24 hours
                ts = start_time + timedelta(hours=i)
                
                # Logic to make Elec and Gas look different
                hour = ts.hour
                if meter.meter_type == "Electric":
                    # High during day (lights/computers), low at night
                    base = 20.0 if 8 <= hour <= 18 else 5.0
                    unit = "kWh"
                else:
                    # High in morning/evening (heating), very low at night/mid-day
                    base = 15.0 if (6 <= hour <= 10 or 17 <= hour <= 21) else 2.0
                    unit = "MJ"

                val = random.uniform(base * 0.8, base * 1.2)
                
                reading = Reading(
                    meter_id=meter.id,
                    timestamp=ts,
                    value=round(val, 2),
                    unit=unit
                )
                all_readings.append(reading)

        db.add_all(all_readings)
        db.commit()
        print("Successfully populated test data!")

    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_test_data()