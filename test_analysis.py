import pandas as pd
from backend.analysis import area_averages, location_summary, filter_data

df = pd.read_csv("data/sample_data/sample_temperature_data.csv")

print(area_averages(df))
print(location_summary(df))
print(filter_data(df, "Hebbal", "Green"))