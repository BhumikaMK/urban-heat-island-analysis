import pandas as pd

from backend.recommendations import advise, get_recommendations

# Priority limits
assert advise(6)[0] == "High"
assert advise(4)[0] == "Medium"
assert advise(3.9)[0] == "Low"

# A place with no green reading
data = pd.DataFrame({
    "location": ["Test"],
    "area_type": ["Built-up"],
    "temperature_c": [35.0]
})
assert get_recommendations(data)["Priority"][0] == "Unknown"

print("All tests passed")