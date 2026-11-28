# El Niño Weather Watch (Global MapAid)

Interactive map of rainfall, maximum temperature and wind for the El Niño hotspot regions:
the past 7 days and the next 7, on a 2° grid, refreshed once a day.

## How it works

The page (`index.html`) never calls the weather service itself. A small script
(`scripts/fetch_weather.py`) downloads the data once a day into `data/weather.json`,
and every visitor reads that file. This keeps the site inside Open-Meteo's free,
non-commercial limits no matter how many people visit: about 2,600 API calls per day,
against a limit of 10,000.

```
index.html                         the map
logo.png                           Global MapAid logo
data/grid.json                     grid cells, countries and regions (fixed)
data/countries-50m.json            country boundaries (Natural Earth, fixed)
data/weather.json                  weather data (replaced every day)
scripts/fetch_weather.py           downloads the weather data
.github/workflows/update-weather.yml   runs the script every day at 05:17 UTC
```

## Set up on GitHub Pages (about 10 minutes, once)

1. Create a new public repository, for example `elnino-weather`.
2. Upload everything in this folder, keeping the folder structure. The `.github`
   folder is hidden on some computers; make sure it is uploaded too.
3. Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. Settings → Actions → General → Workflow permissions: choose "Read and write permissions".
5. Actions tab → "Update weather data" → "Run workflow" to test it. It takes about
   7 minutes. After that it runs by itself every morning.

The map is then live at `https://<your-account>.github.io/elnino-weather/`.

## Embed on globalmapaid.org

Add a Custom HTML block in WordPress:

```html
<iframe src="https://<your-account>.github.io/elnino-weather/"
  width="100%" height="760" style="border:0" loading="lazy"
  title="El Niño Weather Watch"></iframe>
```

## Run the update by hand

```
python scripts/fetch_weather.py
```

## Notes

- Data: Open-Meteo forecast API, best-match model blend, CC BY 4.0. Attribution is shown
  on the map and must stay. Free use is for non-commercial purposes only.
- Past days are model analysis, not station observations.
- The "Updated" tag on the map shows when the data was last refreshed. If it is more than
  a day or two old, check the Actions tab for a failed run.
- Regions and grid size are set in `data/grid.json`. Adding cells increases daily API use.
