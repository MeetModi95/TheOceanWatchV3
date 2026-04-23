## The dashboard showcases temperatures (Sea Surface Temperature), pH levels, Degree Heating Weeks (DHW), and health scores for a variety of USA coral reef locations.

Based on the backend configuration (seed_db.py), the data is sourced and aggregated from the following monitored sites across 5 distinct regions:

#Florida:

Florida Keys, FL
Dry Tortugas, FL
Biscayne Bay, FL
Palm Beach, FL
Broward County, FL

#Hawaii:

Hawaiian Islands (Maui), HI
Papahānaumokuākea, HI
Kaneohe Bay, HI
French Frigate Shoals, HI
#Gulf of Mexico:

Flower Garden Banks, TX
#Caribbean / US Territories:

US Virgin Islands, St. Croix, St. Thomas, and St. John
Puerto Rico, La Parguera and Culebra
#Pacific Territories:

American Samoa, Tutuila and Rose Atoll
Guam, Mariana Islands
CNMI, Saipan
## How the Data is Displayed:

Averages & Timeseries: The main "Temp & pH" charts and the top metrics cards (like "Avg Health" or "Current SST") show regional averages aggregated across all these locations to give a macro view of reef health over the selected historical window (e.g., last 30 days).
Geospatial Map (Site Map): You can see the individual metrics for each specific location by navigating to the map tab, which plots the exact coordinates of these sites and visualizes their localized health conditions.