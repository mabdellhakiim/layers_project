from datetime import datetime, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

DATA = Path("data")
DATA.mkdir(exist_ok=True)


def trip(start, minutes=15, distance=2.5):
    return {
        "VendorID": 1, "tpep_pickup_datetime": start,
        "tpep_dropoff_datetime": start + timedelta(minutes=minutes),
        "passenger_count": 1.0, "trip_distance": distance, "RatecodeID": 1.0,
        "store_and_fwd_flag": "N", "PULocationID": 1, "DOLocationID": 2,
        "payment_type": 1, "fare_amount": 12.0, "extra": 0.0, "mta_tax": 0.5,
        "tip_amount": 2.0, "tolls_amount": 0.0, "improvement_surcharge": 1.0,
        "total_amount": 15.5, "congestion_surcharge": 0.0, "Airport_fee": 0.0,
    }


(DATA / "taxi_zone_lookup.csv").write_text(
    "LocationID,Borough,Zone,service_zone\n"
    "1,EWR,Newark Airport,EWR\n2,Queens,Jamaica Bay,Boro Zone\n"
)

for m in (1, 2, 3):
    good = [trip(datetime(2024, m, d, 8)) for d in range(1, 21)]
    bad = [
        trip(datetime(2024, m, 1, 9), minutes=-5),                  # bad_duration
        trip(datetime(2024, m, 2, 9), distance=0.0),                # zero_distance
        trip(datetime(2023, 6, 1, 9)),                              # wrong_month
        good[0],                                                    # duplicate
        {**trip(datetime(2024, m, 3, 10)), "total_amount": -15.5},  # negative_amount
        {**trip(datetime(2024, m, 4, 10)), "tip_amount": -2.0},     # negative_fare_or_tip
        trip(datetime(2024, m, 5, 10), distance=600.0),             # unrealistic_distance
        trip(datetime(2024, m, 6, 10), minutes=1500),               # duration_over_24h
    ]
    pq.write_table(pa.Table.from_pylist(good + bad),
                   DATA / f"yellow_tripdata_2024-{m:02d}.parquet")