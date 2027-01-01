from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@st.cache_resource          # يتحمّل مرة واحدة بس
def load():
    model = joblib.load(HERE / "model.joblib")
    zones = pd.read_csv(HERE / "zones.csv").fillna("Unknown")
    routes = pd.read_csv(HERE / "routes.csv")
    names = {r.LocationID: f"{r.Zone} ({r.Borough}) #{r.LocationID}"
             for r in zones.itertuples()}
    return model, names, routes


model, names, routes = load()

st.title("🚕 NYC Taxi Fare Estimator")

pickup = st.selectbox("Pickup zone", list(names), format_func=names.get)
dropoff = st.selectbox("Dropoff zone", list(names), format_func=names.get, index=1)

match = routes[(routes.pickup_location_id == pickup) &
               (routes.dropoff_location_id == dropoff)]
typical = float(match.trip_distance.iloc[0]) if len(match) else 2.0

distance = st.number_input("Trip distance (miles)", 0.1, 50.0,
                           min(max(typical, 0.1), 50.0), 0.1,
                           key=f"distance_{pickup}_{dropoff}")
if not len(match):
    st.info("No data for this route. Please enter the distance yourself.")

day = st.selectbox("Day", range(7), format_func=lambda d: DAYS[d])
hour = st.slider("Hour", 0, 23, 12)

if st.button("Estimate fare"):
    zone_type = pd.CategoricalDtype(categories=range(1, 266))
    row = pd.DataFrame({
        "trip_distance": [distance],
        "pickup_location_id": pd.Series([pickup], dtype=zone_type),
        "dropoff_location_id": pd.Series([dropoff], dtype=zone_type),
        "hour": [hour],
        "day_of_week": [day],
    })
    fare = max(float(model.predict(row)[0]), 3.0)
    st.metric("Estimated fare", f"${fare:.2f}")
    st.caption("Fare only: tips, tolls and surcharges are not included. "
               "Trained on January to March 2024 trips.")