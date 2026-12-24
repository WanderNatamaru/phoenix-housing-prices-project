import pandas as pd
from pandas import DataFrame

# Get a data frame from the csv
# dtype={"RegionName": "string"} means "treat the ZIP code column as text, not a number."
data_frame: DataFrame = pd.read_csv("zhvi_zip.csv", dtype={"RegionName": "string"})
latest: str= data_frame.columns[-1]

# Prints the overall stats of the table
print("Rows and columns:", data_frame.shape)
# df.columns[:9] takes the first 9 names ([:9] means "from the start up to, but not including, position 9"), and .tolist() turns them into a plain list for printing.
print("First columns:", data_frame.columns[:9].tolist())
print("Latest month:", latest)

# Checks each metro name for Phoenix and filters those columns
phoenix: DataFrame = data_frame[data_frame["Metro"].str.contains("Phoenix", na=False)]
print("Phoenix-area ZIP codes:", len(phoenix))
print(phoenix[["RegionName", "City", "CountyName", latest]].head(10))
