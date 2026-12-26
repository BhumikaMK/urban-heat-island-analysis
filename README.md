# Urban Heat Island Analysis

A Streamlit dashboard that compares temperatures between built-up and green areas in Bengaluru.

## Features
- CSV upload with data validation
- Average temperature of built-up and green areas
- Data quality warnings
- Temperature comparison, trend and location charts
- Bengaluru heat map
- Hotspots and recommendations
- PDF report with tables, chart, hotspots and recommendations

## Data
`data/bengaluru_surface_temperature.csv` contains Landsat 8 and 9 land surface temperatures (March to May 2026) from Google Earth Engine, at one built-up and one green point each for Jayanagar, Whitefield and Hebbal. The Jayanagar green point is in Lalbagh. These are surface temperatures, not air temperatures.

## How to run (Windows)
Requires Python 3.12 or newer.

```
git clone https://github.com/BhumikaMK/urban-heat-island-analysis.git
cd urban-heat-island-analysis
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Dataset format
CSV columns: `location`, `area_type` (Built-up or Green), `latitude`, `longitude`, `temperature_c`, `date`.

Sample file: `data/sample_data/sample_temperature_data.csv` (made-up values for testing).

