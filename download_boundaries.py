import json
import os
import urllib.request

import pandas as pd

URL = (
    "https://services1.arcgis.com/mpVYz37anSdrK4d8/ArcGIS/rest/services/"
    "Census2020_ZCTAs/FeatureServer/0/query"
    "?where=1%3D1&outFields=ZCTA5CE20&outSR=4326"
    "&maxAllowableOffset=0.0003&geometryPrecision=5&f=geojson"
)

# Get all the shapes of the ZIPs
with urllib.request.urlopen(URL) as response:
    shapes = json.load(response)

# Takes the ZIP shapes needed
wanted = set(pd.read_csv("zip_outlook.csv", dtype={"zip": "string"})["zip"].astype(str))
shapes["features"] = [
    f for f in shapes["features"] if f["properties"]["ZCTA5CE20"] in wanted
]

found = {f["properties"]["ZCTA5CE20"] for f in shapes["features"]}
print("Shapes kept:", len(found), "of", len(wanted))
print("ZIPs with no shape:", sorted(wanted - found))

# Dump the ZIP shapes in a folder
os.makedirs("static", exist_ok=True)
with open("static/zips.geojson", "w") as file:
    json.dump(shapes, file)