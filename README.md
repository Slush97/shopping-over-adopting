# Shopping over adopting

**What decides which shelter animals find a home?** An interactive dashboard of 156,205 cat and dog outcomes from the Austin Animal Center, 2014–2024.

OM 422 Visual Analytics final project · Isabella Williams, Eliott Humes, Sarah Francis and Anika Zimmer

[![Dashboard screenshot](docs/assets/dashboard.png)](docs/index.html)

The page reads as a short story with one question per section, following the same storyline as our Power BI report. Each chart sits inside the text that explains it:

1. **Overview.** Are more shelter animals finding homes? Shows KPIs (total outcomes, adoption rate, change from the year before), adoption rate by year for cats and dogs, and the outcome mix.
2. **Drivers.** Who waits the longest? Shows adoption rate by age group and common breeds against their species benchmark.
3. **Seasonality.** When do adoptions slow down? Shows adoption rate by month and a month × year heatmap.
4. **Breed detail.** How does one breed compare? Shows any breed with 500+ outcomes against its species, year by year.

Filters for species, years and age group apply across the page, and a toggle switches between the plain adoption rate and the rate excluding returns to owner. Every chart has hover details and a data table in its caption.

## Key findings

| | |
|---|---|
| **Trend** | Adoption rose from 40% to 65% between 2014 and 2024: dogs 43% → 66%, cats 37% → 64%. |
| **Age** | 61% of dogs under 1 are adopted, against 29% of dogs aged 8+ (2.1×). Cats dip at 1–3 years (39%). |
| **Breed** | Pit Bull Mix is the most common dog (9,726 outcomes) and the least adopted of the 12 dog breeds with 1,000+ outcomes: 43% against 50.3% for all dogs. Herding mixes lead at 58–59%. |
| **Season** | April (41%) and May (43%) are the weakest months; December (59%) is the strongest. |
| **Measurement** | 24% of dog outcomes are returns to owner, against 4% for cats. Excluding them, dogs are adopted more often than cats (66% vs 54%). |

## Run it locally

The page loads `docs/data/dashboard.json`, so serve the folder rather than opening the file directly:

```sh
python -m http.server -d docs 8000
# open http://localhost:8000
```

To publish it, enable GitHub Pages from the `docs/` folder on `main`.

## Regenerate the data

The browser never sees row-level data. `scripts/build_data.py` turns the cleaned CSV into about 50 KB of counts (species × year × age group × month, and breed × year × age group), and the page computes every rate from those counts. It uses only the Python standard library (3.9+).

```sh
python scripts/build_data.py   # data/outcomes_clean.csv -> docs/data/dashboard.json
python scripts/check_data.py   # reconciles the JSON with the CSV and the figures above
```

`check_data.py` recomputes totals by species, year, age group, month, outcome type and breed straight from the CSV and compares them with the JSON. It also checks the headline numbers quoted in this README: 156,205 outcomes, 79,294 adoptions, a 50.76% adoption rate.

## Repository layout

| Path | Contents |
|---|---|
| `docs/index.html` | The dashboard: one self-contained HTML file (CSS, SVG charts, no libraries) |
| `docs/data/dashboard.json` | Pre-aggregated counts the dashboard reads (generated) |
| `scripts/` | `build_data.py` (aggregation) and `check_data.py` (reconciliation) |
| `data/outcomes_clean.csv` | Cleaned dataset: cats and dogs, full years 2014–2024 (156,205 rows) |

## Data and definitions

City of Austin. (2025). *Austin Animal Center outcomes (10/01/2013 to 05/05/2025)* [Data set]. City of Austin Open Data Portal. https://data.austintexas.gov/Health-and-Community-Services/Austin-Animal-Center-Outcomes/9t4d-g238

The raw file has 173,775 rows. Cleaning, done in R for the course project, kept cats and dogs (94% of rows) and the full years 2014–2024.

- **Adoption rate** = adoptions ÷ all outcomes.
- **Adoption rate excluding returns to owner** = adoptions ÷ outcomes that were not a return to owner. Lost pets reclaimed by their family were never up for adoption.
- **Species benchmark** = the adoption rate of all animals of the same species under the same year and age filters.
- Cat breed labels mostly describe coat length, and the shelter switched from "Domestic Shorthair Mix" to "Domestic Shorthair" around 2019, so compare those two with care.

## Credits

Isabella Williams, Eliott Humes, Sarah Francis and Anika Zimmer, OM 422 Visual Analytics. Analysis in R (tidyverse, ggplot2) and Power BI. The dashboard's colors and type follow our final presentation's "Shelter Sage" theme. Built with assistance from Claude (Anthropic).
