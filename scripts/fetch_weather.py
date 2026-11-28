"""Fetch the past 7 and next 7 days of daily weather for every grid cell in
data/grid.json from Open-Meteo, and write data/weather.json for the map.

Run once a day (the GitHub Action in .github/workflows/update-weather.yml does
this automatically). Standard library only, Python 3.9+.

Open-Meteo free tier: under 600 calls/minute and 10,000/day. Each location in a
14-day request counts as 2 calls, so ~1,300 cells cost ~2,600 calls per run.
Batches are spaced to stay well under the per-minute limit.
"""
import json, time, urllib.request, urllib.parse, urllib.error, datetime, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GRID = json.loads((ROOT / "data" / "grid.json").read_text())
OUT = ROOT / "data" / "weather.json"
BATCH = 100          # locations per request (= 200 weighted calls)
PAUSE = 30           # seconds between batches -> ~400 calls/minute
VARS = {"rain": "precipitation_sum", "tmax": "temperature_2m_max", "wind": "wind_speed_10m_max"}
SCALE = {"rain": 10, "tmax": 10, "wind": 1}   # values stored as integers (rain and tmax in tenths)


def fetch(cells, attempt=0):
    q = urllib.parse.urlencode({
        "latitude": ",".join(str(c[1]) for c in cells),
        "longitude": ",".join(str(c[0]) for c in cells),
        "daily": ",".join(VARS.values()),
        "past_days": 7, "forecast_days": 7, "timezone": "GMT", "wind_speed_unit": "kmh",
    })
    req = urllib.request.Request("https://api.open-meteo.com/v1/forecast?" + q,
                                 headers={"User-Agent": "GlobalMapAid-ElNino-map/1.0 (globalmapaid.org)"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 429 and attempt < 4:
            wait = 70 * (attempt + 1)
            print(f"  rate limited, waiting {wait}s", flush=True)
            time.sleep(wait)
            return fetch(cells, attempt + 1)
        raise
    return data if isinstance(data, list) else [data]


def main():
    cells = GRID["cells"]
    out = {k: [] for k in VARS}
    dates = None
    for i in range(0, len(cells), BATCH):
        chunk = cells[i:i + BATCH]
        print(f"cells {i + 1}-{i + len(chunk)} of {len(cells)}", flush=True)
        for loc in fetch(chunk):
            d = loc["daily"]
            dates = d["time"]
            for k, v in VARS.items():
                out[k].append([None if x is None else round(x * SCALE[k]) for x in d[v]])
        if i + BATCH < len(cells):
            time.sleep(PAUSE)
    doc = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "source": "Open-Meteo forecast API (best-match model blend), CC BY 4.0",
        "dates": dates, "scale": SCALE, **out,
    }
    OUT.write_text(json.dumps(doc, separators=(",", ":")))
    print("wrote", OUT, OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
