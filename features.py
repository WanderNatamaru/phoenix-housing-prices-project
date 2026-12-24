FEATURES = ["rel_3m", "rel_12m", "rel_36m", "price_vs_metro"]


def add_features(table):
    by_month = table.groupby("month")

    table["metro_12m"] = by_month["change_12m"].transform("mean")
    table["rel_3m"] = table["change_3m"] - by_month["change_3m"].transform("mean")
    table["rel_12m"] = table["change_12m"] - table["metro_12m"]
    table["rel_36m"] = table["change_36m"] - by_month["change_36m"].transform("mean")
    table["price_vs_metro"] = table["price"] / by_month["price"].transform("mean")
    table["rel_target"] = table["target"] - by_month["target"].transform("mean")

    return table