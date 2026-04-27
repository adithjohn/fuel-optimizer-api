
import os
import functools
import pandas as pd

CSV_PATH = os.path.join(os.path.dirname(__file__), "fuel_prices.csv")

MPG = 10
MAX_RANGE_MILES = 500
SAFE_RANGE_MILES = MAX_RANGE_MILES * 0.85


@functools.lru_cache(maxsize=1)
def load_stations():
    df = pd.read_csv(CSV_PATH)

    df = df.rename(columns={
        "Truckstop Name": "name",
        "City": "city",
        "State": "state",
        "Retail Price": "price",
    })

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["name", "city", "state", "price"])

    return df.sort_values("price").reset_index(drop=True)


def plan_optimal_stops(distance_miles):
    stations = load_stations()

    if stations.empty:
        raise ValueError("No valid fuel stations found in CSV")

    stops = []
    mile_marker = SAFE_RANGE_MILES
    station_index = 0

    while mile_marker < distance_miles:
        station = stations.iloc[station_index % len(stations)]

        gallons = SAFE_RANGE_MILES / MPG
        cost = gallons * station["price"]

        stops.append({
            "stop_number": len(stops) + 1,
            "approx_mile_marker": round(mile_marker, 2),
            "name": station["name"],
            "city": station["city"],
            "state": station["state"],
            "price_per_gallon": round(float(station["price"]), 3),
            "gallons": round(gallons, 2),
            "cost": round(cost, 2),
        })

        mile_marker += SAFE_RANGE_MILES
        station_index += 1

    cheapest_price = stations.iloc[0]["price"]
    total_cost = (distance_miles / MPG) * cheapest_price

    return stops, round(total_cost, 2)
