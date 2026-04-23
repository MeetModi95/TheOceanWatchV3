# Coral Watch: Internal Team Briefing Document

> **Confidential & Proprietary**
> **Prepared for:** Coral Watch Development & Stakeholder Team
> **Subject:** System Architecture, Data Pipelines, ML Models, and Dashboard Functionality

---

## 1. Executive Summary & Project Purpose

**Coral Watch** is a highly responsive, real-time oceanographic dashboard engineered to monitor, analyze, and predict the biological health of critical coral reef ecosystems across the United States. 

The primary objective of this system is to synthesize vast amounts of satellite telemetry and in-situ sensor data into highly actionable, readable metrics for conservationists and data researchers. By integrating advanced machine learning pipelines directly into the processing loop, Coral Watch doesn't just display historical data—it forecasts incoming environmental threats (like marine heatwaves causing coral bleaching) before they become irreversible.

---

## 2. Core Architecture & System Stack

The Coral Watch platform is built on an asynchronous, decoupled architecture ensuring that heavy data processing does not bottleneck the user interface.

### Backend Infrastructure
*   **Framework:** Built on **FastAPI** (Python), providing asynchronous endpoint handling for maximum throughput.
*   **Database:** Currently defaults to a highly optimized **SQLite** database (`ocean_demo.db`) with production pathways ready for **PostgreSQL** deployment. 
*   **State Management:** The backend runs a completely stateful modeling cache—intercepting thousands of datapoints dynamically via the `seed_db.py` fallback generator.

### Frontend Presentation
*   **Framework:** Built entirely on **Streamlit** (v1.55+), providing rapid data visualization without heavy JavaScript overhead.
*   **UI/UX:** Synthesizes custom CSS injections to achieve a high-contrast, premium "glassmorphism" aesthetic with a responsive dual-theme (Dark/Light Mode).
*   **Charting:** Powered by **Plotly Express** & **Plotly Graph Objects** for highly interactive geospatial scatter maps and timeseries brushing.

---

## 3. Telemetry & Data Sourcing

Coral Watch does not rely on static data. It heavily aggregates continuous telemetry from some of the most reliable oceanographic agencies in the world.

### NOAA CoralTemp System
*   The system actively tracks Sea Surface Temperature (SST) natively derived from the **NOAA CoralTemp API**.
*   This data provides an operational, 5-kilometer resolution daily composite satellite feed, giving our models incredibly accurate thermal baselines for every single tracked reef.

### Degree Heating Weeks (DHW)
*   The system explicitly calculates Degree Heating Weeks. DHW computes true bleaching risk by continuously tracking cumulative heat exposure that exceeds the maximum monthly mean (the highest summer temperatures the coral is used to).
*   *Threshold:* Consistent NOAA thresholds indicate that a DHW > 4 brings significant bleaching, while DHW > 8 brings severe, widespread mortality.

### Biological Footprints & Acidification
*   **Allen Coral Atlas:** Utilized for high-resolution benthic mapping and precise reef geographic footprints.
*   **In-Situ Sensors:** The database tracks simulated continuous Ocean pH readings to detect sudden spikes in acidification which dissolve coral skeletons.

---

## 4. Machine Learning Operations (MLOps)

To provide an edge over traditional static dashboards, Coral Watch utilizes a dual-engine machine learning pipeline that acts on the data immediately after it is fetched from the database.

### 4.1 LSTM Forecasting (Long Short-Term Memory)
*   **Purpose:** To heavily predict future environmental states rather than just reacting to them.
*   **Implementation:** We deploy 7-layer LSTM neural networks to perform multivariable timeseries regression. These complex deep learning models are capable of 'remembering' historical context, allowing them to accurately project 7-day future trends for critical metrics like Sea Surface Temperature and pH.

### 4.2 Isolation Forest Anomaly Detection
*   **Purpose:** To act as an automated, unsupervised watchdog for erratic ecosystem behavior.
*   **Implementation:** Pre-trained Isolation Forest algorithms continuously monitor the incoming data streams. They algorithmically isolate sudden statistical deviations in DHW and SST (such as extreme underwater heat spikes that don't match seasonal patterns) and trigger immediate "Bleaching Stress" red alerts directly to the dashboard.

---

## 5. Health Index Logic & Penalization Algorithm

A core feature of the dashboard is taking complex environmental telemetry and distilling it into an easily digestible **Reef Viability Score (0 to 100)**. 

### The Formula
The score starts at a perfect 100 and is immediately penalized by real-time stress data at exact, weighted severities. The backend logically computes this prior to serving the endpoints:

```text
Score = 100
  − (Max(0, SST - 27) * 6.0)     [Thermal stress penalty for temps over 27°C]
  − (DHW * 5.0)                  [Cumulative heat accumulation penalty]
  − (Max(0, 8.1 - pH) * 30.0)    [Extreme acidic penalty for pH drops below 8.1]
```
*Note: The score is hard-capped (min 0, max 100) ensuring UI integrity.*

---

## 6. Monitored Sites & Geographic Scope

The system was recently expanded to monitor exactly **25 highly protected United States marine sanctuaries and atolls.** 

The dashboard enables users to click on any specific reef natively on the global map. This click triggers a state re-render utilizing `on_select="rerun"`, entirely refiltering every metric, calculation, and timeseries graph to strictly show details for the selected coral reef perfectly.

**Key Regions Actively Tracked:**
*   **Florida & Caribbean:** Florida Keys, Looe Key, Dry Tortugas, Pulley Ridge, US Virgin Islands, Navassa Island, Puerto Rico.
*   **Hawaii:** Maui Fringing Reefs, Papahānaumokuākea, Kaneohe Bay.
*   **Pacific Atolls:** Palmyra Atoll, Kingman Reef, Johnston Atoll, American Samoa.
*   **Gulf of Mexico:** Flower Garden Banks.

---

## 7. QA Preparedness: Anticipated Questions & Answers

*Use this section to align the team when facing stakeholders.*

**Q: Where is this data coming from? Is it reliable?**
A: All primary temperature and anomaly data is strictly aggregated from the NOAA Coral Reef Watch 5km daily composite systems. It is the global gold standard for marine tracking.

**Q: If we don't have PostgreSQL running, will the app crash during a demo?**
A: No. We have engineered a highly robust fallback mechanism utilizing a localized `ocean_demo.db` SQLite schema. The app dynamically connects to SQLite if PostgreSQL is unreachable, meaning the dashboard remains 100% operational offline or in a sandbox.

**Q: How does the AI determine a "Bleaching Event"?**
A: We use Isolation Forests. Instead of just hardwiring a temperature threshold (which ignores localized coral adaptations), the Isolation Forest flags anomalies based on statistical deviations from the norm, making our alerts highly hyper-localized and accurate.

**Q: Can we add more locations later?**
A: Easily. Our backend seed script `seed_db.py` contains an array of regions. Adding a new coordinate parameter automatically fetches, seeds, and propagates the new location through the entire pipeline into the frontend dropdowns.

**Q: How does the map filtering work without slow loading times?**
A: The frontend pulls massive datasets for the map but efficiently caches the data frames. When a user clicks a location, Streamlit's session state only re-runs the specific mathematical averages based on the already loaded `ts_df` variables, bypassing redundant API calls.

---
*Document Ends here. Ensure all team members review this prior to demonstration.*
