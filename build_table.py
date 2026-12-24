import pandas as pd
from pandas import DataFrame

data_frame: DataFrame = pd.read_csv("zhvi_zip.csv", dtype={"RegionName": "string"})
phoenix: DataFrame = data_frame[data_frame["Metro"].str.contains("Phoenix", na=False)]

month_cols: DataFrame = data_frame.columns[9:]

# set_index("RegionName") makes the ZIP code the row label instead of a plain column. 
# [month_cols] keeps only the price columns.
# .T is to flip the table so that rows and columns swap
price: DataFrame = phoenix.set_index("RegionName")[month_cols].T
price.index = pd.to_datetime(price.index, format="%Y-%m-%d") # Converts months to real dates

print("Missing values per ZIP (worst 5):")
print(price.isna().sum().sort_values(ascending=False).head(5))

# Keep prices from 2012 and onward
price = price.loc["2012":].dropna(axis=1)
# .dropna(axis=1) drops any column (axis=1 for columns, axis=0 for rows)
print("ZIP codes kept:", price.shape[1])

# Create the table!
table = pd.DataFrame({
    "price": price.stack(),
    "change_3m": price.pct_change(3).stack(),
    "change_12m": price.pct_change(12).stack(),
    "change_36m": price.pct_change(36).stack(),
    "target": (price.shift(-12) / price - 1).stack(),
})
table.index.names = ["month", "zip"]

table.to_csv("table.csv")
print("Rows with a known answer:", len(table.dropna()))
print(table.dropna().tail())
