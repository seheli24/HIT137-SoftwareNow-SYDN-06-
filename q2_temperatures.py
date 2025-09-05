

"""
Q2: Analyse temperature data across ALL CSVs in folder.

Inputs: stations_group_*.csv with columns:
- STATION_NAME
- January, February, ... , December  (numeric temperatures; NaN allowed)

Outputs:
- average_temp.txt                 (Seasonal averages across ALL stations, ALL years)
- largest_temp_range_station.txt   (Station(s) with max (max-min))
- temperature_stability_stations.txt (Most stable/most variable by population std dev)
"""

import os
from glob import glob
import numpy as np
import pandas as pd

MONTHS = ["January","February","March","April","May","June",
          "July","August","September","October","November","December"]

OUT_AVG  = "average_temp.txt"
OUT_RANGE = "largest_temp_range_station.txt"
OUT_STAB  = "temperature_stability_stations.txt"


def month_to_season(month_name: str) -> str:
    m = month_name.lower()
    if m in ("december","january","february"):
        return "Summer"
    if m in ("march","april","may"):
        return "Autumn"
    if m in ("june","july","august"):
        return "Winter"
    return "Spring"


def load_all() -> pd.DataFrame:
    frames = []
    # Look for CSV files in the temperatures folder (relative path from current location)
    paths = sorted(glob("../../../temperatures/stations_group_*.csv"))
    print(f"Looking for CSV files in: {os.path.abspath('../../../temperatures/')}")
    print(f"Found {len(paths)} CSV files: {[os.path.basename(p) for p in paths]}")

    for p in paths:
        try:
            df = pd.read_csv(p)
        except Exception:
            df = pd.read_csv(p, encoding="latin-1")
        if "STATION_NAME" not in df.columns or not all(m in df.columns for m in MONTHS):
            continue
        long_df = df.melt(
            id_vars=["STATION_NAME"],
            value_vars=MONTHS,
            var_name="Month",
            value_name="Temp"
        )
        frames.append(long_df)
    if not frames:
        return pd.DataFrame(columns=["STATION_NAME","Month","Temp"])
    return pd.concat(frames, ignore_index=True)


def write_seasonal_average(data: pd.DataFrame) -> None:
    data = data.copy()
    data["Season"] = data["Month"].apply(month_to_season)
    seasonal = data.groupby("Season")["Temp"].mean().round(2)
    with open(OUT_AVG, "w", encoding="utf-8") as f:
        for s in ["Summer","Autumn","Winter","Spring"]:
            if s in seasonal.index:
                f.write(f"{s}: {seasonal.loc[s]}°C\n")


def write_largest_range(data: pd.DataFrame) -> None:
    stats = data.groupby("STATION_NAME")["Temp"].agg(["min","max"])
    stats["range"] = (stats["max"] - stats["min"]).round(2)
    stats["min"] = stats["min"].round(2)
    stats["max"] = stats["max"].round(2)
    max_range = stats["range"].max()
    top = stats[stats["range"] == max_range].sort_index()
    with open(OUT_RANGE, "w", encoding="utf-8") as f:
        for st, row in top.iterrows():
            f.write(f"Station {st}: Range {row['range']}°C (Max: {row['max']}°C, Min: {row['min']}°C)\n")


def write_stability(data: pd.DataFrame) -> None:
    # population std dev (ddof=0), ignoring NaNs
    stds = data.groupby("STATION_NAME")["Temp"].apply(lambda s: float(np.nanstd(s.values, ddof=0)))
    min_std = round(stds.min(), 2)
    max_std = round(stds.max(), 2)
    most_stable = sorted([k for k, v in stds.items() if round(v, 2) == min_std])
    most_variable = sorted([k for k, v in stds.items() if round(v, 2) == max_std])
    with open(OUT_STAB, "w", encoding="utf-8") as f:
        f.write(f"Most Stable: {', '.join(most_stable)}: StdDev {min_std}°C\n")
        f.write(f"Most Variable: {', '.join(most_variable)}: StdDev {max_std}°C\n")


def main():
    data = load_all()
    if data.empty:
        print("No usable CSV files found (expecting stations_group_*.csv with monthly columns).")
        return
    write_seasonal_average(data)
    write_largest_range(data)
    write_stability(data)
    print("Wrote:", OUT_AVG, OUT_RANGE, OUT_STAB)


if __name__ == "__main__":
    main()
