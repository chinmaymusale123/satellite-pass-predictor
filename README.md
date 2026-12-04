# Satellite Pass Predictor

A small Python command-line tool that predicts upcoming visible passes of the
International Space Station (ISS) for a ground-station location.

## Features

- Fetches current ISS orbital data from CelesTrak.
- Predicts passes for the next 24 hours by default.
- Shows rise, peak, and set times in UTC, plus maximum elevation.
- Lets you set the location, prediction window, and minimum elevation.

## Requirements

Python 3.9 or newer.

## Run

```bash
python -m pip install -r requirements.txt
python main.py --lat 37.7749 --lon -122.4194
```

Optional settings:

```bash
python main.py --lat 37.7749 --lon -122.4194 --hours 48 --min-elevation 20
```

Pass predictions depend on current orbital data and are estimates, not
guaranteed observations. The program needs an internet connection to retrieve
the latest ISS data.
