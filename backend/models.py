from sqlalchemy import Column, Integer, Float, Date, Boolean, String, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class OceanMetrics(Base):
    __tablename__ = "ocean_metrics"
    id = Column(Integer, primary_key=True)
    date = Column(Date)
    latitude = Column(Float)
    longitude = Column(Float)
    location_name = Column(String(120), nullable=True)
    sst = Column(Float)
    dhw = Column(Float)
    ph = Column(Float, nullable=True)
    health_score = Column(Float)
    anomaly = Column(Boolean)
    forecast_ph = Column(Float, nullable=True)
    forecast_sst = Column(Float, nullable=True)


class ReefSite(Base):
    __tablename__ = "reef_sites"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True)
    latitude = Column(Float)
    longitude = Column(Float)
    region = Column(String(60))           # e.g. "Florida", "Hawaii", "Caribbean"
    reef_type = Column(String(60))        # e.g. "Barrier", "Fringing", "Patch"
    protection_status = Column(String(80))# e.g. "National Marine Sanctuary"
    area_km2 = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)

