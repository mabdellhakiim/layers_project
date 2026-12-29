import io
import os
import sys
from pathlib import Path

import psycopg2
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COLUMNS = [
    "VendorID", "tpep_pickup_datetime", "tpep_dropoff_datetime",
    "passenger_count", "trip_distance", "RatecodeID", "store_and_fwd_flag",
    "PULocationID", "DOLocationID", "payment_type", "fare_amount", "extra",
    "mta_tax", "tip_amount", "tolls_amount", "improvement_surcharge",
    "total_amount", "congestion_surcharge", "Airport_fee",
]


def load_zones(cur):
    with open(DATA_DIR / "taxi_zone_lookup.csv", encoding="utf-8") as f:
        cur.execute("TRUNCATE raw.taxi_zone_lookup")
        cur.copy_expert("COPY raw.taxi_zone_lookup FROM STDIN WITH CSV HEADER", f)
    print("Loaded taxi zones")


def load(month: str):
    file = pq.ParquetFile(DATA_DIR / f"yellow_tripdata_{month}.parquet")
    names = ",".join([c.lower() for c in COLUMNS] + ["source_month"])

    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        dbname="taxi",
        user="taxi",
        password=os.getenv("DB_PASSWORD", "taxi"),
    )

    try:
        with conn, conn.cursor() as cur:
            load_zones(cur)
            cur.execute("DELETE FROM raw.yellow_trips WHERE source_month = %s", (month,))

            total = 0
            for batch in file.iter_batches(batch_size=100_000, columns=COLUMNS):
                table = pa.Table.from_batches([batch])
                table = table.append_column("source_month", pa.array([month] * table.num_rows))

                buf = io.BytesIO()
                pacsv.write_csv(table, buf, pacsv.WriteOptions(include_header=False))
                buf.seek(0)

                cur.copy_expert(f"COPY raw.yellow_trips ({names}) FROM STDIN WITH CSV", buf)
                total += table.num_rows
                print(f"Loaded {total:,} rows")

        print(f"Successfully loaded {total:,} rows for {month}")
    finally:
        conn.close()


if __name__ == "__main__":
    load(sys.argv[1])