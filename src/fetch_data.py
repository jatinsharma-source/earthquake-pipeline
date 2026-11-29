
import argparse
import json
import sqlite3
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
import pandas as pd

BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
RAW_DIR = Path("EarthquakeProject/data/raw")
PROCESSED_DIR = Path("EarthquakeProject/data/processed")
DB_PATH = Path("EarthquakeProject/data/earthquakes.db")


def month_ranges(start_date, end_date):
    current = start_date.replace(day=1)
    while current <= end_date:
        next_month = current.replace(day=28) + timedelta(days=4)
        last_day = next_month - timedelta(days=next_month.day)
        month_end = min(last_day, end_date)
        yield current.strftime("%Y-%m-%d"), month_end.strftime("%Y-%m-%d")
        current = (last_day + timedelta(days=1)).replace(day=1)


def fetch_chunk(start_str, end_str, min_magnitude):
    params = {
        "format": "geojson",
        "starttime": start_str,
        "endtime": end_str,
        "minmagnitude": min_magnitude,
        "orderby": "time",
        "limit": 20000,
    }
    resp = requests.get(BASE_URL, params=params, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(
            f"USGS API returned status {resp.status_code} for "
            f"{start_str} to {end_str}: {resp.text[:200]}"
        )
    return resp.json()


def flatten_geojson(geojson):
    features = geojson.get("features", [])
    if not features:
        return pd.DataFrame()

    records = []
    for feat in features:
        props = feat.get("properties", {}) or {}
        geom = feat.get("geometry", {}) or {}
        coords = geom.get("coordinates", [])

        record = {
            "id": feat.get("id"),
            "type": feat.get("type"),
            "mag": props.get("mag"),
            "magType": props.get("magType"),
            "place": props.get("place"),
            "time": props.get("time"),
            "updated": props.get("updated"),
            "tz": props.get("tz"),
            "url": props.get("url"),
            "detail": props.get("detail"),
            "felt": props.get("felt"),
            "cdi": props.get("cdi"),
            "mmi": props.get("mmi"),
            "alert": props.get("alert"),
            "status": props.get("status"),
            "tsunami": props.get("tsunami"),
            "sig": props.get("sig"),
            "net": props.get("net"),
            "code": props.get("code"),
            "ids": props.get("ids"),
            "sources": props.get("sources"),
            "types": props.get("types"),
            "nst": props.get("nst"),
            "dmin": props.get("dmin"),
            "rms": props.get("rms"),
            "gap": props.get("gap"),
            "magError": props.get("magError"),
            "magNst": props.get("magNst"),
            "longitude": coords[0] if len(coords) > 0 else None,
            "latitude": coords[1] if len(coords) > 1 else None,
            "depth_km": coords[2] if len(coords) > 2 else None,
        }
        records.append(record)

    return pd.DataFrame(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--minmag", type=float, default=2.5)
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    start_date = datetime.strptime(args.start, "%Y-%m-%d")
    end_date = datetime.strptime(args.end, "%Y-%m-%d")

    all_frames = []
    chunk_num = 0

    for start_str, end_str in month_ranges(start_date, end_date):
        chunk_num += 1
        print(f"[Chunk {chunk_num}] Fetching {start_str} to {end_str} ...")
        try:
            geojson = fetch_chunk(start_str, end_str, args.minmag)
        except Exception as exc:
            print(f"  ERROR: {exc}")
            continue

        if chunk_num == 1:
            sample_path = RAW_DIR / f"usgs_sample_{start_str}_{end_str}.json"
            with open(sample_path, "w", encoding="utf-8") as f:
                json.dump(geojson, f, indent=2)
            print(f"  Saved raw JSON sample: {sample_path}")

        count = geojson.get("metadata", {}).get("count", "?")
        print(f"  Returned {count} events.")

        df = flatten_geojson(geojson)
        if not df.empty:
            all_frames.append(df)

        time.sleep(1)

    if not all_frames:
        print("No data fetched. Exiting.")
        sys.exit(1)

    raw_df = pd.concat(all_frames, ignore_index=True)
    print(f"\nTotal flattened rows: {len(raw_df)}")

    csv_path = PROCESSED_DIR / "earthquakes_raw.csv"
    raw_df.to_csv(csv_path, index=False)
    print(f"Saved raw CSV: {csv_path}")

    conn = sqlite3.connect(DB_PATH)
    raw_df.to_sql("earthquakes_raw", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved SQLite database: {DB_PATH} (table: earthquakes_raw)")


if __name__ == "__main__":
    main()
