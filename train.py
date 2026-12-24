import pandas as pd
from pandas import DataFrame
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

# Read from cleaned table
table: DataFrame = pd.read_csv("table.csv", parse_dates=["month"], dtype={"zip": "string"})
table = table.dropna() # Drop any data with empty values

by_month = table.groupby("month")

# Computes the average of each column within each month's group, then writes it back onto every row of that month.
table["metro_12m"] = by_month["change_12m"].transform("mean")
table["rel_3m"] = table["change_3m"] - by_month["change_3m"].transform("mean")
table["rel_12m"] = table["change_12m"] - table["metro_12m"]
table["rel_36m"] = table["change_36m"] - by_month["change_36m"].transform("mean")
table["price_vs_metro"] = table["price"] / by_month["price"].transform("mean")
table["rel_target"] = table["target"] - by_month["target"].transform("mean")

# These are what the model will try to guess: the changes in 3 months, 12 months, 36 months, price versus metro on avg
features: list[str] = ["rel_3m", "rel_12m", "rel_36m", "price_vs_metro"]

# Training uses months up to Nov 2022, and testing uses months after Nov 2023
train: DataFrame = table[table["month"] <= "2022-11-30"]
test: DataFrame = table[table["month"] > "2023-11-30"]
print("Training rows:", len(train), "| Test rows:", len(test))

def report(label, guess):
    error = mean_absolute_error(test["target"], guess)
    print(f"{label}: {error * 100:.2f} points")

report("Baseline A (ZIP repeats its own last year)", test["change_12m"])
report("Baseline B (ZIP repeats the metro's last year)", test["metro_12m"])


models = {
    "linear": LinearRegression(),
    "forest": RandomForestRegressor(n_estimators=100, min_samples_leaf=20,
                                    random_state=42, n_jobs=-1),
}

for name, model in models.items():
    model.fit(train[features], train["rel_target"])
    offset = model.predict(test[features])
    report(f"{name} (metro's last year + learned offset)", test["metro_12m"] + offset)
    
def report_offset(label, offset_guess):
    error = mean_absolute_error(test["rel_target"], offset_guess)
    print(f"{label}: {error * 100:.2f} points")

print("--- ZIP-level differences only ---")
report_offset("Guess 0 (every ZIP matches the metro)", [0] * len(test))

for name, model in models.items():
    report_offset(f"{name}", model.predict(test[features]))