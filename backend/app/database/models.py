from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Campus(Base):
    __tablename__="campus"

    id=Column(Integer, primary_key=True, index=True)
    name=Column(String, nullable=False)
    location=Column(String)

    buildings = relationship("Building", back_populates="campus")

class Building(Base):
    __tablename__="buildings"

    id=Column(String,primary_key=True,index=True)
    name=Column(String,nullable=False)
    campus_id=Column(Integer,ForeignKey("campus.id"))
    address=Column(String)

    campus=relationship("Campus",back_populates="buildings")
    meters=relationship("Meter",back_populates="building")

class Meter(Base):
    __tablename__="meters"

    id=Column(String,primary_key=True,index=True)
    name = Column(String, nullable=False)
    building_id=Column(String,ForeignKey("buildings.id"))
    meter_type=Column(String)
    status=Column(Boolean, default=True)

    building=relationship("Building",back_populates="meters")
    readings=relationship("Reading",back_populates="meter")

class Reading(Base):
    __tablename__="readings"

    id=Column(Integer,primary_key=True,index=True)
    meter_id=Column(String,ForeignKey("meters.id"))
    timestamp=Column(DateTime)
    value=Column(Float)
    max=Column(Float)
    min=Column(Float)
    unit=Column(String)

    meter=relationship("Meter",back_populates="readings")



