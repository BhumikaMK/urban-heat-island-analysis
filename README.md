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

## In progress
- Temperature charts
- Bengaluru heat map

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

