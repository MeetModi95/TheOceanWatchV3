from datetime import date, timedelta
import random

import backend.database as db
from backend.models import OceanMetrics, ReefSite

# Expanded USA coral reef locations with metadata
REEF_LOCATIONS = [
    # Florida
    {"name": "Florida Keys, FL",              "lat":  24.5551, "lon": -81.7800,
     "region": "Florida", "reef_type": "Barrier", "protection": "Florida Keys NMS",
     "area": 9600.0, "notes": "Third-largest barrier reef system in the world"},
    {"name": "Dry Tortugas, FL",              "lat":  24.6285, "lon": -82.8732,
     "region": "Florida", "reef_type": "Patch / Barrier", "protection": "Dry Tortugas National Park",
     "area": 260.0, "notes": "Remote fort reef, minimal human impact"},
    {"name": "Biscayne Bay, FL",              "lat":  25.4500, "lon": -80.1667,
     "region": "Florida", "reef_type": "Patch", "protection": "Biscayne National Park",
     "area": 700.0, "notes": "Patch reefs along SE Florida coast"},
    {"name": "Palm Beach, FL",                "lat":  26.7056, "lon": -80.0364,
     "region": "Florida", "reef_type": "Fringing", "protection": "None",
     "area": 150.0, "notes": "Northern limit of stony coral growth in SE Florida"},
    {"name": "Broward County, FL",            "lat":  26.1224, "lon": -80.0900,
     "region": "Florida", "reef_type": "Linear", "protection": "Coral ECA",
     "area": 350.0, "notes": "Three linear reef tracts parallel to shore"},

    # Hawaii
    {"name": "Hawaiian Islands (Maui), HI",   "lat":  20.7984, "lon":-156.3319,
     "region": "Hawaii", "reef_type": "Fringing", "protection": "State Marine Reserve",
     "area": 410.0, "notes": "Fringing reefs along Maui coast, high biodiversity"},
    {"name": "Papahānaumokuākea, HI",         "lat":  25.0700, "lon":-170.6600,
     "region": "Hawaii", "reef_type": "Atoll", "protection": "Papahānaumokuākea MNM",
     "area": 1508870.0, "notes": "Largest protected area in the US, UNESCO World Heritage"},
    {"name": "Kaneohe Bay, HI",               "lat":  21.4504, "lon":-157.8015,
     "region": "Hawaii", "reef_type": "Patch / Fringing", "protection": "State Waters",
     "area": 42.0, "notes": "Patch and fringing reefs, coral recovery study site"},
    {"name": "French Frigate Shoals, HI",     "lat":  23.7837, "lon":-166.1753,
     "region": "Hawaii", "reef_type": "Atoll", "protection": "Papahānaumokuākea MNM",
     "area": 940.0, "notes": "Important nesting site for Hawaiian green sea turtles"},

    # Gulf of Mexico
    {"name": "Flower Garden Banks, TX",       "lat":  27.8800, "lon": -93.8200,
     "region": "Gulf of Mexico", "reef_type": "Bank", "protection": "Flower Garden Banks NMS",
     "area": 145.0, "notes": "Northernmost coral reefs in the US, extremely healthy"},

    # Caribbean / US Territories
    {"name": "US Virgin Islands, St. Croix",  "lat":  17.7300, "lon": -64.7500,
     "region": "Caribbean", "reef_type": "Fringing / Barrier", "protection": "Buck Island NM",
     "area": 76.0, "notes": "Elkhorn coral barrier reef, NOAA monitoring station"},
    {"name": "US Virgin Islands, St. Thomas", "lat":  18.3358, "lon": -64.9308,
     "region": "Caribbean", "reef_type": "Fringing", "protection": "Virgin Islands Marine Sanctuary",
     "area": 64.0, "notes": "High tourism impact, active restoration programs"},
    {"name": "US Virgin Islands, St. John",   "lat":  18.3358, "lon": -64.7500,
     "region": "Caribbean", "reef_type": "Fringing", "protection": "VI Coral Reef NM",
     "area": 50.0, "notes": "Virgin Islands National Park, scenic reef snorkeling"},
    {"name": "Puerto Rico, La Parguera",      "lat":  17.9700, "lon": -67.0500,
     "region": "Caribbean", "reef_type": "Shelf-edge", "protection": "Biosphere Reserve",
     "area": 120.0, "notes": "NOAA CREWS buoy site, long-term monitoring since 1999"},
    {"name": "Puerto Rico, Culebra",          "lat":  18.3009, "lon": -65.2830,
     "region": "Caribbean", "reef_type": "Fringing", "protection": "Culebra NWR",
     "area": 38.0, "notes": "Rich coral diversity in shallow waters"},

    # Pacific Territories
    {"name": "American Samoa, Tutuila",       "lat": -14.2756, "lon":-170.7020,
     "region": "Pacific", "reef_type": "Fringing", "protection": "National Park of American Samoa",
     "area": 36.0, "notes": "Only US National Park south of the equator"},
    {"name": "American Samoa, Rose Atoll",    "lat": -14.5486, "lon":-168.1500,
     "region": "Pacific", "reef_type": "Atoll", "protection": "Rose Atoll MNM",
     "area": 34800.0, "notes": "Coralline algae-dominated atoll, pristine conditions"},
    {"name": "Guam, Mariana Islands",         "lat":  13.4443, "lon": 144.7937,
     "region": "Pacific", "reef_type": "Fringing", "protection": "War in the Pacific NHP",
     "area": 108.0, "notes": "Diverse Indo-Pacific coral species"},
    {"name": "CNMI, Saipan",                  "lat":  15.1850, "lon": 145.7500,
     "region": "Pacific", "reef_type": "Fringing / Barrier", "protection": "Managaha MCA",
     "area": 65.0, "notes": "Important reef flat and lagoon system"},
]


def seed_db(days=90):
    """Seed the database with realistic demo data across US reef locations."""
    db.init_db()
    if db.SessionLocal is None:
        raise RuntimeError("Database session not initialized")

    session = db.SessionLocal()

    # Clear existing data
    session.query(OceanMetrics).delete()
    session.query(ReefSite).delete()
    session.commit()

    # --- Seed reef_sites table ---
    for loc in REEF_LOCATIONS:
        session.add(ReefSite(
            name=loc["name"],
            latitude=round(loc["lat"], 4),
            longitude=round(loc["lon"], 4),
            region=loc["region"],
            reef_type=loc["reef_type"],
            protection_status=loc["protection"],
            area_km2=loc.get("area"),
            notes=loc.get("notes"),
        ))
    session.commit()
    print(f"Seeded {len(REEF_LOCATIONS)} reef sites.")

    # --- Seed ocean_metrics table ---
    # For each day, generate a reading for EVERY location
    base_date = date.today()
    rows = []
    random.seed(42)  # Reproducible data

    for i in range(days):
        d = base_date - timedelta(days=(days - 1 - i))

        for loc in REEF_LOCATIONS:
            # Base SST varies by latitude (tropical = warmer)
            lat_factor = max(0, 1.0 - abs(loc["lat"]) / 30.0)  # warmer near equator
            seasonal = 0.8 * math.sin(2 * math.pi * (i / 365.0))  # seasonal variation
            base_sst = 26.5 + lat_factor * 3.0 + seasonal + random.uniform(-0.5, 1.0)

            # DHW — normally low, occasional spikes
            base_dhw = max(0, random.uniform(-0.5, 2.0))
            if random.random() < 0.08:  # 8% chance of spike
                base_dhw += random.uniform(2.0, 6.0)

            # pH — slightly lower in warmer / more acidified areas
            base_ph = 8.12 - lat_factor * 0.05 + random.uniform(-0.10, 0.05)

            # Health score — composite
            health = max(0, min(100,
                100
                - (base_sst - 27) * 6
                - base_dhw * 5
                - max(0, 8.1 - base_ph) * 30
            ))

            is_anomaly = base_sst > 29.5 or base_dhw > 4.0 or base_ph < 7.98

            rows.append(OceanMetrics(
                date=d,
                latitude=round(loc["lat"], 4),
                longitude=round(loc["lon"], 4),
                location_name=loc["name"],
                sst=round(base_sst, 2),
                dhw=round(base_dhw, 2),
                ph=round(base_ph, 3),
                health_score=round(health, 1),
                anomaly=is_anomaly,
                forecast_ph=round(base_ph + random.uniform(-0.04, 0.04), 3),
                forecast_sst=round(base_sst + random.uniform(-0.4, 0.6), 2),
            ))

    session.add_all(rows)
    session.commit()
    session.close()
    print(f"Seeded {len(rows)} ocean metric readings "
          f"({days} days × {len(REEF_LOCATIONS)} sites).")


import math

if __name__ == "__main__":
    seed_db()
