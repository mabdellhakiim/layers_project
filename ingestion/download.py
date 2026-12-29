import sys
from pathlib import Path

import requests

BASE_URL = "https://d37ci6vzurychx.cloudfront.net"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def download(url: str, path: Path) -> Path:
    if path.exists():
        print(f"Already exists: {path.name}")
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")

    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)

    tmp.rename(path)
    print(f"Downloaded: {path.name}")
    return path


def extract(month: str):
    name = f"yellow_tripdata_{month}.parquet"
    download(f"{BASE_URL}/trip-data/{name}", DATA_DIR / name)
    download(f"{BASE_URL}/misc/taxi_zone_lookup.csv",
             DATA_DIR / "taxi_zone_lookup.csv")


if __name__ == "__main__":
    extract(sys.argv[1])