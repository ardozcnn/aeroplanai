# AeroPlan AI — Drone Flight Planner & Mission Analytics

AeroPlan AI is an end-to-end Python-based autonomous flight planning and AI-powered mission analytics engine for Unmanned Aerial Vehicles (UAV/Drones).

## Key Features
- **Autonomous Waypoint Generation**: Creates lawnmower grid survey patterns dynamically over selected Areas of Interest (AOI).
- **AI Flight Duration Prediction**: Uses a Machine Learning model (RandomForest) to estimate flight time and battery draw based on distance, payload, and wind conditions.
- **Telemetry Data Analytics**: Visualizes post-flight telemetry (Battery %, Speed, Altitude) using interactive dashboards.
- **MAVLink/QGroundControl Export**: Downloads generated waypoints as JSON mission files ready for flight controllers.

## Tech Stack
- **Language**: Python 3.10+
- **Web Dashboard**: Streamlit
- **GIS & Mapping**: Folium, Shapely
- **Machine Learning & Data**: Scikit-Learn, Pandas, NumPy

## Installation & Running
```bash
git clone [https://github.com/your-username/AeroPlan-AI.git](https://github.com/your-username/AeroPlan-AI.git)
cd AeroPlan-AI
pip install -r requirements.txt
streamlit run app.py
