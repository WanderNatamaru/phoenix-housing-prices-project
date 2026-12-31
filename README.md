# Phoenix ZIP Outlook (Phoenix Project)

An interactive map of the Phoenix metro. Hover over a ZIP code to see its typical
home price, its recent price change, and whether a simple model expects it to
outperform or lag the metro average over the next 12 months.

![Map screenshot](doc/screenshots/app-screenshot.png)

## What it does

- Pulls monthly ZIP-level home values (Zillow Home Value Index) for 145 Phoenix-area ZIP codes
- Builds a time-aware training table and evaluates models against baselines
- Serves each ZIP's latest numbers through a FastAPI JSON API
- Draws the results on a Leaflet map, colored by outlook

**What it does not do:** predict a ZIP's future price in dollars. I tried that first,
and it didn't work (see below).

## Results

Everything below is scored on months the models never saw. Training uses months up to
Nov 2022, and testing uses Dec 2023 onward. The one-year gap is deliberate: each
training row's answer is the growth over the following 12 months, so test months
immediately after training would overlap with it and prevent time leakage.

Errors are mean absolute error in percentage points of 12-month growth (lower is better).

**Attempt 1: predict each ZIP's growth directly**

| Method | Error |
|---|---|
| Baseline: repeat last year's growth | 3.92 |
| Linear regression | 10.21 |
| Random forest | 6.82 |

Both models lost badly. Average growth was +10.7% in the training period and -1.7% in the
test period, so the models learned boom-era behavior and were tested in a different market.

**Attempt 2: metro-wide growth plus a learned ZIP offset**

| Method | Error |
|---|---|
| Baseline A: ZIP repeats its own last year | 3.92 |
| Baseline B: ZIP repeats the metro's last year | 4.00 |
| Linear + offset | 3.91 |
| Random forest + offset | 4.12 |

A tie. The whole-market miss (about 4 points) dominates the error, and nothing here
predicts the market's direction.

**Scoring only the part the model is meant to predict** (how much a ZIP beats or lags
the metro):

| Method | Error |
|---|---|
| Guess 0 (every ZIP matches the metro) | 1.53 |
| Linear regression | **1.40** |
| Random forest | 1.91 |

The linear model beats the "no skill" guess by 0.13 points (about 8.5% less error).
The random forest is worse than guessing zero, probably because it fits boom-era quirks
in a small, noisy dataset.

The final model is the linear one, retrained on all available data. Its weights show
what it learned: `rel_3m` 0.847, `rel_36m` 0.119, `rel_12m` -0.018, `price_vs_metro` 0.002.
In other words, it is mostly a short-term momentum signal: ZIPs that recently pulled
ahead of the metro tend to keep pulling ahead for a while.

## What I learned

- **Always compare against a baseline.** Both first-attempt models looked reasonable
  until I compared them with "repeat last year," which beat them.
- **Split by time, not randomly.** Neighboring months are nearly identical, so a random
  split would leak the answer to the model.
- **Rows aren't independent.** All ZIPs move together in a given month, so the 3,480 test
  rows are closer to a few dozen independent observations. The small improvement could
  easily not hold up in another period.
- **Predict the part you can.** Market-wide direction wasn't predictable with these
  features. Relative differences between ZIPs showed a small signal.

## Limitations

- The outlook labels are **rankings**: the ZIPs are split into thirds (lagging, in line,
  outperforming), so a third land in each group by construction. Check the
  "vs. metro" number in points, which is often under 1 point and is a weak signal.
- The gain over guessing zero is small, and I tested on one period only.
- I used Zillow's *smoothed* series, which blends neighboring months and may make trends
  look more persistent than they are. I haven't tested how much this inflates the momentum signal.
- Zillow's value is a typical mid-tier home value for the ZIP, not the price of any specific house.
- Map areas are Census ZIP Code Tabulation Areas (ZCTAs), which approximate ZIP codes;
  a few ZIPs may have no shape.
- This is a learning project, not financial or investment advice. I am using this as a basic introduction to Machine Learning.

## Run it

Python 3.10+ is recommended.

```
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**1. Get the data.** Download the Zillow Home Value Index, *ZHVI All Homes (SFR, Condo/Co-op)
Time Series, Smoothed, Seasonally Adjusted ($)*, **ZIP Code** level, from
https://www.zillow.com/research/data/ and save it as `zhvi_zip.csv` in the project
folder. (It is not included in this repo. See Zillow's terms of use.)

**2. Build everything:**

```
python build_table.py          # training table from the Zillow file
python train.py                # optional: reproduces the evaluation above
python build_outlook.py        # trains the final model, writes zip_outlook.csv
python download_boundaries.py  # downloads ZIP shapes into static/zips.geojson
python -m uvicorn app:app --reload # Run the app
```

**3. Open** http://127.0.0.1:8000/ for the map, or http://127.0.0.1:8000/docs for the API.

## API

- `GET /zips`: all ZIPs
- `GET /zips/{zip_code}`: one ZIP, or 404 if unknown

Example response for `/zips/85225` (Nov 2026 data):

```json
{
  "zip": "85225",
  "city": "Chandler",
  "price": 432998,
  "change_3m_pct": -0.53,
  "change_12m_pct": -1.97,
  "vs_metro_pts": -0.36,
  "outlook": "lagging"
}
```

## Project structure

```
build_table.py          builds table.csv (features and targets per ZIP per month)
features.py             shared feature calculations
train.py                time-split evaluation against baselines
build_outlook.py        trains the final model, writes zip_outlook.csv
download_boundaries.py  fetches ZIP shapes for the map
app.py                  FastAPI service, also serves the map page
static/                 index.html, map.js, styles.css, zips.geojson, all other resources
```

## Data sources

- Home values: [Zillow Research data](https://www.zillow.com/research/data/) (ZHVI)
- ZIP boundaries: US Census Bureau 2020 ZCTAs
- Map tiles: © OpenStreetMap contributors

## Possible next steps

- Automated tests and a Dockerfile
- A single refresh command for Zillow's monthly updates
- A color legend on the map
- A second feature source (Census income and home-age data) to predict price *levels*
