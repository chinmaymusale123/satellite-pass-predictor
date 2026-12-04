import argparse
from datetime import datetime, timedelta, timezone
from urllib.request import urlopen

from skyfield.api import EarthSatellite, load, wgs84

TLE_URL = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=tle"


def get_iss(ts):
    with urlopen(TLE_URL, timeout=15) as response:
        lines = response.read().decode("utf-8").strip().splitlines()

    if len(lines) < 3:
        raise RuntimeError("Could not retrieve valid ISS orbital data.")

    return EarthSatellite(lines[1], lines[2], lines[0], ts)


def main():
    parser = argparse.ArgumentParser(description="Predict upcoming ISS passes.")
    parser.add_argument("--lat", type=float, required=True, help="Observer latitude")
    parser.add_argument("--lon", type=float, required=True, help="Observer longitude")
    parser.add_argument("--hours", type=int, default=24, help="Prediction window")
    parser.add_argument(
        "--min-elevation", type=float, default=10,
        help="Minimum elevation in degrees for a pass to count",
    )
    args = parser.parse_args()

    ts = load.timescale()
    satellite = get_iss(ts)
    station = wgs84.latlon(args.lat, args.lon)

    start = datetime.now(timezone.utc)
    t0 = ts.from_datetime(start)
    t1 = ts.from_datetime(start + timedelta(hours=args.hours))

    times, events = satellite.find_events(
        station, t0, t1, altitude_degrees=args.min_elevation
    )

    passes = []
    current = None

    for time, event in zip(times, events):
        if event == 0:  # Rise
            current = {"rise": time}
        elif event == 1 and current:  # Highest point
            current["peak"] = time
        elif event == 2 and current and "peak" in current:  # Set
            current["set"] = time
            passes.append(current)
            current = None

    print(f"\nISS passes for lat={args.lat}, lon={args.lon} (UTC)")
    print(f"Minimum elevation: {args.min_elevation}°\n")

    if not passes:
        print("No qualifying passes found in this time window.")
        return

    for number, p in enumerate(passes, start=1):
        peak_altitude = (satellite - station).at(p["peak"]).altaz()[0].degrees
        rise = p["rise"].utc_datetime().strftime("%Y-%m-%d %H:%M")
        peak = p["peak"].utc_datetime().strftime("%H:%M")
        set_time = p["set"].utc_datetime().strftime("%H:%M")

        print(
            f"{number}. Rise: {rise} | Peak: {peak} | Set: {set_time} "
            f"| Max elevation: {peak_altitude:.1f}°"
        )


if __name__ == "__main__":
    main()
