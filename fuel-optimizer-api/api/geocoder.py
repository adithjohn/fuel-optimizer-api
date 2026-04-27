
import requests
from functools import lru_cache

import os
import requests
from functools import lru_cache

ORS_API_KEY = os.getenv("ORS_API_KEY")
@lru_cache(maxsize=100)
def geocode_location(place: str):
    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": ORS_API_KEY
    }

    params = {
        "text": place,   # ✅ IMPORTANT (no ", USA" for now)
        "size": 1,
    }

    r = requests.get(url, headers=headers, params=params, timeout=10)

    print("GEOCODE STATUS:", r.status_code)
    print("GEOCODE RESPONSE:", r.text[:200])

    if r.status_code != 200:
        raise ValueError(f"Geocoding failed: {r.text}")

    data = r.json()

    if not data.get("features"):
        raise ValueError(f"Location not found: {place}")

    lon, lat = data["features"][0]["geometry"]["coordinates"]
    return lat, lon


def get_route(lat1, lon1, lat2, lon2):
    url = "https://api.openrouteservice.org/v2/directions/driving-car"

    headers = {
        "Authorization": ORS_API_KEY
    }

    body = {
        "coordinates": [[lon1, lat1], [lon2, lat2]]
    }

    r = requests.post(url, json=body, headers=headers, timeout=30)

    print("ROUTE STATUS:", r.status_code)
    print("ROUTE RESPONSE:", r.text[:200])

    if r.status_code != 200:
        raise ValueError(f"Route API failed: {r.text}")

    return r.json()


def decode_polyline(encoded):
    coords = []
    index = 0
    lat = 0
    lng = 0

    while index < len(encoded):
        for is_lng in [False, True]:
            shift = 0
            result = 0
            while True:
                b = ord(encoded[index]) - 63
                index += 1
                result |= (b & 0x1F) << shift
                shift += 5
                if b < 0x20:
                    break

            delta = ~(result >> 1) if result & 1 else result >> 1

            if is_lng:
                lng += delta
            else:
                lat += delta

        coords.append((lat / 1e5, lng / 1e5))

    return coords
