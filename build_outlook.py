import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from features import FEATURES, add_features

table = pd.read_csv("table.csv", parse_dates=["month"], dtype={"zip": "string"})
table = add_features(table)

# Drop rows only if one of them is missing
known = table.dropna(subset=FEATURES + ["rel_target"])
model = LinearRegression()
model.fit(known[FEATURES], known["rel_target"])
print(pd.Series(model.coef_, index=FEATURES).round(3))

latest_month = table["month"].max()
latest = table[table["month"] == latest_month].dropna(subset=FEATURES).copy()
latest["offset"] = model.predict(latest[FEATURES])
latest["outlook"] = pd.qcut(
    latest["offset"], 3, labels=["lagging", "in line", "outperforming"]
)

names = pd.read_csv("zhvi_zip.csv", dtype={"RegionName": "string"})
names = names[["RegionName", "City"]].rename(columns={"RegionName": "zip"})
latest = latest.merge(names, on="zip")

columns = ["zip", "City", "price", "change_3m", "change_12m", "offset", "outlook"]
latest[columns].to_csv("zip_outlook.csv", index=False)
joblib.dump(model, "model.joblib")
print(latest[columns].head())