import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import st_folium
from shapely.geometry import Polygon, Point
from sklearn.ensemble import RandomForestRegressor
import json

st.set_page_config(
    page_title="AeroPlan AI - Drone Flight Planner",
    page_icon="✈️",
    layout="wide"
)

st.title("AeroPlan AI: Drone Flight Planner & Mission Analytics")
st.caption("Autonomous Waypoint Generation, AI Flight Risk Analytics & Web GIS Dashboard")


@st.cache_resource
def train_ai_flight_model():
    """Simulates training an AI model to predict drone flight battery consumption & duration."""
    np.random.seed(42)
    X = np.random.rand(200, 3) * [15, 1000, 12]
    y = (X[:, 0] * 3.5) + (X[:, 1] * 0.005) + (X[:, 2] * 1.2) + np.random.normal(0, 1, 200)
    
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X, y)
    return model

ai_model = train_ai_flight_model()

def generate_grid_waypoints(bounds, spacing_meters=0.002):
    """Generates a lawnmower pattern waypoint grid for autonomous drone survey."""
    min_lat, min_lon, max_lat, max_lon = bounds
    lats = np.arange(min_lat, max_lat, spacing_meters)
    lons = np.arange(min_lon, max_lon, spacing_meters)
    
    waypoints = []
    for i, lat in enumerate(lats):
        current_lons = lons if i % 2 == 0 else lons[::-1]
        for lon in current_lons:
            waypoints.append((lat, lon))
            
    return waypoints

def calculate_path_distance(waypoints):
    """Calculates total flight path distance in kilometers (approximate)."""
    total_dist = 0.0
    for i in range(len(waypoints) - 1):
        p1 = Point(waypoints[i][1], waypoints[i][0])
        p2 = Point(waypoints[i+1][1], waypoints[i+1][0])
        total_dist += p1.distance(p2) * 111
    return total_dist

st.sidebar.header("Mission Parameters")
drone_type = st.sidebar.selectbox("Drone Platform", ["Quadcopter Recon-X", "Fixed-Wing Mapper-1", "VTOL Explorer"])
payload_weight = st.sidebar.slider("Payload Weight (grams)", 0, 1500, 350)
target_altitude = st.sidebar.slider("Flight Altitude (meters AGL)", 30, 150, 60)
wind_speed = st.sidebar.slider("Estimated Wind Speed (m/s)", 0.0, 15.0, 4.5)

st.sidebar.divider()
st.sidebar.subheader("Area of Interest (AOI)")
default_lat, default_lon = 39.9208, 32.8541
grid_resolution = st.sidebar.select_slider("Grid Density (Survey Resolution)", options=["Low", "Medium", "High"], value="Medium")

spacing_map = {"Low": 0.003, "Medium": 0.002, "High": 0.001}
spacing = spacing_map[grid_resolution]

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Mission Map & Flight Path")
    
    lat_delta, lon_delta = 0.008, 0.012
    bounds = (default_lat - lat_delta, default_lon - lon_delta, default_lat + lat_delta, default_lon + lon_delta)
    
    waypoints = generate_grid_waypoints(bounds, spacing_meters=spacing)
    total_distance_km = calculate_path_distance(waypoints)
    
    ai_input = np.array([[total_distance_km, payload_weight, wind_speed]])
    predicted_flight_time = ai_model.predict(ai_input)[0]
    
    m = folium.Map(location=[default_lat, default_lon], zoom_start=15, tiles="OpenStreetMap")
    
    folium.PolyLine(waypoints, color="#2563eb", weight=3, opacity=0.8, tooltip="Flight Route").add_to(m)
    
    for idx, (lat, lon) in enumerate(waypoints):
        color = "green" if idx == 0 else ("red" if idx == len(waypoints)-1 else "blue")
        popup_text = "Takeoff Point" if idx == 0 else ("Landing Point" if idx == len(waypoints)-1 else f"WP {idx+1}")
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=4,
            color=color,
            fill=True,
            fill_color=color,
            tooltip=popup_text
        ).add_to(m)
        
    st_folium(m, width="100%", height=500)

with col2:
    st.subheader("AI Flight Analytics")
    
    st.metric(label="Total Waypoints", value=len(waypoints))
    st.metric(label="Estimated Path Distance", value=f"{total_distance_km:.2f} km")
    st.metric(label="AI Predicted Duration", value=f"{predicted_flight_time:.1f} mins")
    
    st.markdown("### Mission Risk Assessment")
    if wind_speed > 10.0 or predicted_flight_time > 25.0:
        st.error("HIGH RISK: Wind speed or estimated duration exceeds safe battery limits.")
    elif wind_speed > 6.0:
        st.warning("MODERATE RISK: Monitor wind resistance during operation.")
    else:
        st.success("LOW RISK: Mission parameters within optimal envelope.")
        
    st.divider()
    mission_json = {
        "drone": drone_type,
        "altitude_m": target_altitude,
        "waypoints": [{"id": i+1, "lat": lat, "lon": lon, "alt": target_altitude} for i, (lat, lon) in enumerate(waypoints)]
    }
    
    st.download_button(
        label="Export Waypoints (JSON/QGC)",
        data=json.dumps(mission_json, indent=4),
        file_name="aeroplan_mission_waypoints.json",
        mime="application/json"
    )

st.divider()
st.subheader("Telemetry & Performance Analysis (Post-Flight)")

np.random.seed(101)
time_steps = np.arange(0, int(predicted_flight_time * 60), 5)
telemetry_df = pd.DataFrame({
    "Time (s)": time_steps,
    "Altitude (m)": target_altitude + np.random.normal(0, 1.5, len(time_steps)),
    "Battery (%)": np.linspace(100, max(10, 100 - (predicted_flight_time * 3)), len(time_steps)),
    "Ground Speed (m/s)": np.clip(12 + np.random.normal(0, 2, len(time_steps)), 0, 20)
})

tab1, tab2 = st.tabs(["Battery Consumption", "Speed & Altitude Profiles"])

with tab1:
    st.line_chart(telemetry_df, x="Time (s)", y="Battery (%)")
with tab2:
    st.line_chart(telemetry_df, x="Time (s)", y=["Altitude (m)", "Ground Speed (m/s)"])
