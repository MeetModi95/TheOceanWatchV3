# Coral Watch 🌊

Coral Watch is a highly responsive, real-time oceanographic dashboard engineered to monitor, analyze, and predict the biological health of critical coral reef ecosystems across the United States. 

The primary objective of this system is to synthesize vast amounts of satellite telemetry and in-situ sensor data into highly actionable, readable metrics for conservationists. By integrating advanced machine learning pipelines, Coral Watch attempts to forecast incoming environmental threats (like marine heatwaves causing coral bleaching) before they become irreversible.

## 🌟 Key Features

- **Multi-Location Tracking:** Real-time metrics for 25 specific US reef sites including the Florida Keys, Hawaiian Atolls, Puerto Rico, and the Pacific Territories.
- **Glassmorphism Dashboard:** An aesthetically modern, high-contrast dashboard running on **Streamlit** (supports Dark and Light mode).
- **ML Anomaly Detection:** Real-time Isolation Forest and LSTM pipelines to automatically detect bleeding heatwaves (DHW spikes) before they hit fatal thresholds.
- **Interactive Geospatial View:** Fully interactive, state-managed scatter maps using Plotly explicitly tuned for high-performance rendering.

---

## 🏗️ Technical Architecture

```text
6:00 AM Daily Trigger
         ↓
┌─────────────────────────────────────┐
│   NOAA + GOA-ON + Allen (Fetch)     │
└─────────────┬───────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Data Cleaning & Validation        │
└─────────────┬───────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   ML Pipeline                       │
│   ├─ LSTM Forecasting               │
│   └─ Anomaly Detection              │
└─────────────┬───────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   PostgreSQL / SQLite (Demo Data)   │
└─────────────┬───────────────────────┘
              ↓
    ┌─────────┴──────────┐
    ↓                    ↓
┌────────────┐   ┌──────────────┐
│ FastAPI    │   │ Streamlit    │
│ (REST API) │   │ (Dashboard)  │
└────────────┘   └──────────────┘
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.10+
- Streamlit and Uvicorn

### 1. Installation

```bash
git clone <repository_url>
cd "Meet Dashboard 2"
pip install -r requirements.txt
```

### 2. Seed the Demo Database
If you do not have an active PostgreSQL connection, you can immediately seed the local demonstration database:
```bash
python seed_db.py
```
This script dynamically simulates realistic marine telemetry across all 25 tracked habitats and enables the application to run entirely offline.

### 3. Start the Backend API
```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
This exposes the REST API required to compute anomaly scores and route data to the frontend.

### 4. Start the Streamlit Dashboard
Open a new terminal window and run:
```bash
python -m streamlit run frontend/version2.py
```
The dashboard will launch locally at `http://localhost:8501`. 

---

## 🎯 Reef Health Index Logic

A core feature of the dashboard is the **Reef Viability Score (0 to 100)**:

```text
Score = 100
  − (Max(0, SST - 27) * 6.0)     [Thermal penalty for °C > 27]
  − (DHW * 5.0)                  [Cumulative heat accumulation penalty]
  − (Max(0, 8.1 - pH) * 30.0)    [Extreme acidic penalty for pH < 8.1]
```
Scores below 25 immediately trigger critical bleaching red-alerts on the frontend view.

## 📚 Internal Documentation
- [Team Briefing](./Coral_Watch_Team_Briefing.md): Detailed internal documentation about system intent.
- [IEEE Research Paper](./IEEE_RESEARCH_PAPER.md): Comprehensive academic overview of our methodology and MLOps performance.

## 📜 License
MIT License - Open for conservation usage.
