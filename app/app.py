from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

st.set_page_config(page_title="NYC Taxi Fare", page_icon="🚕")


@st.cache_resource          # يتحمّل مرة واحدة بس
def load():
    model = joblib.load(HERE / "model.joblib")
    zones = pd.read_csv(HERE / "zones.csv").fillna("Unknown")
    routes = pd.read_csv(HERE / "routes.csv")
    names = {r.LocationID: f"{r.Zone} ({r.Borough}) #{r.LocationID}"
             for r in zones.itertuples()}
    distances = {(r.pickup_location_id, r.dropoff_location_id): r.trip_distance
                 for r in routes.itertuples()}
    return model, names, distances


model, names, distances = load()

st.title("🚕 NYC Taxi Fare Estimator")

pickup = st.selectbox("Pickup zone", list(names), format_func=names.get)
dropoff = st.selectbox("Dropoff zone", list(names), format_func=names.get, index=1)
day = st.selectbox("Day", range(7), format_func=lambda d: DAYS[d])
hour = st.slider("Hour", 0, 23, 12)

# المسافة المعتادة للمسار، ولو مش موجود نجرب العكس
distance = distances.get((pickup, dropoff)) or distances.get((dropoff, pickup))

if not distance:
    st.warning("No data for this route. Please choose other zones.")
    st.stop()

st.write(f"Typical distance: **{distance:.1f} miles**")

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