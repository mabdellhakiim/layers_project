import sys
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

REQUIRED = {
    "tpep_pickup_datetime", "tpep_dropoff_datetime", "pulocationid",
    "dolocationid", "trip_distance", "payment_type",
    "fare_amount", "tip_amount", "total_amount",
}


def validate(month: str):
    file = pq.ParquetFile(DATA_DIR / f"yellow_tripdata_{month}.parquet")
    names = {n.lower(): n for n in file.schema_arrow.names}

    missing = REQUIRED - set(names)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if file.metadata.num_rows == 0:
        raise ValueError("File is empty")

    col = names["tpep_pickup_datetime"]
    pickups = file.read(columns=[col]).column(col)
    share = pc.mean(pc.equal(pc.strftime(pickups, format="%Y-%m"), month)).as_py()
    if share < 0.9:
        raise ValueError(f"Only {share:.0%} of trips are in {month}")

    print(f"Valid: {month}, {file.metadata.num_rows:,} rows")


if __name__ == "__main__":
    validate(sys.argv[1])