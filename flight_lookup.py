
#!/usr/bin/env python3

import sys
import requests
import json

if len(sys.argv) != 2:
    print(f"Usage: {sys.argv[0]} ICAO_HEX")
    sys.exit(1)

hex_id = sys.argv[1].strip().lower()

# Get live aircraft data
url = f"https://api.adsb.lol/v2/hex/{hex_id}"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    aircraft_data = response.json()

    aircraft = aircraft_data.get("ac", [])

    if not aircraft:
        print("Aircraft not found.")
        sys.exit(1)

    plane = aircraft[0]

    callsign = plane.get("flight", "").strip()
    lat = plane.get("lat")
    lon = plane.get("lon")

    print(f"Aircraft: {hex_id.upper()}")
    print(f"Callsign: {callsign}")
    print(f"Position: {lat}, {lon}")

    if not callsign or lat is None or lon is None:
        print("Missing callsign or position.")
        sys.exit(1)

    # Query routeset
    route_url = "https://api.adsb.lol/api/0/routeset"
    payload = {
        "planes": [{
            "callsign": callsign,
            "lat": lat,
            "lng": lon
        }]
    }


    headers = {
        "Accept": "*/*",
        "Content-Type": "application/json",
        "Origin": "https://api.adsb.lol",
        "Referer": "https://api.adsb.lol/docs?utm_source=chatgpt.com",
        "User-Agent": "Mozilla/5.0",
    }

    response = requests.post(
        route_url,
        json=payload,
        headers=headers,
        timeout=10
    )

    print("\nRouteset HTTP status:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))
    print("Raw response:")
    print(repr(response.text[:3000]))

    response.raise_for_status()

    print("\nRoute response:")
    print(json.dumps(response.json(), indent=2))

except requests.RequestException as e:
    print(f"Request failed: {e}")

