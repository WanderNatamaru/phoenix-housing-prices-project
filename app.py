import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Phoenix ZIP Outlook")

outlook = pd.read_csv("zip_outlook.csv", dtype={"zip": "string"}).set_index("zip")

# Returns basic information about a row
def to_record(zip_code, row):
    return {
        "zip": zip_code,
        "city": row["City"],
        "price": round(row["price"]),
        "change_3m_pct": round(row["change_3m"] * 100, 2),
        "change_12m_pct": round(row["change_12m"] * 100, 2),
        "vs_metro_pts": round(row["offset"] * 100, 2),
        "outlook": row["outlook"],
    }


@app.get("/zips")
def all_zips():
    return [to_record(z, row) for z, row in outlook.iterrows()]


@app.get("/zips/{zip_code}")
def one_zip(zip_code: str):
    if zip_code not in outlook.index:
        raise HTTPException(status_code=404, detail="ZIP code not found")
    return to_record(zip_code, outlook.loc[zip_code])

app.mount("/", StaticFiles(directory="static", html=True))

"""
python -m uvicorn app:app --reload # Run the app and go to http://127.0.0.1:8000/
"""