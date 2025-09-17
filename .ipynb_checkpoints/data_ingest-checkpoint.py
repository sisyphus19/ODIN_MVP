"""
data_ingest.py
- Download historical NOAA / OMNI time series (2012-2018) and cache locally.
- Download or fetch TLEs from CelesTrak for the same historical windows (Space-Track may be needed for archived TLE).
"""

import os
import requests
import pandas as pd
from datetime import datetime

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# Example: fetch OMNI hourly (uses OMNIWeb FTP endpoints or HTTP)
# For demo we provide a function that accepts a local CSV (offline) or
# you can implement direct HTTP/FTP fetching using OMNI docs.

def load_local_omni_csv(path):
    """Load a pre-downloaded OMNI CSV into a DataFrame (user provides)."""
    return pd.read_csv(path, parse_dates=['time_tag'])

def fetch_celestrak_tle(baseline="active"):
    """Fetch latest TLEs from celestrak group (e.g., 'active', 'visual', 'stations')."""
    url = f"https://celestrak.org/NORAD/elements/{baseline}.txt"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    raw = r.text
    # return raw TLE text; SGP4 parser can read it.
    return raw

# Placeholder: function to map user timestamp seed -> nearest OMNI file.
def get_historical_seed_data(seed_timestamp: datetime):
    """
    For a given seed timestamp (2012-01-01 .. 2018-12-31),
    user should have pre-downloaded OMNI hourly CSVs for that period or the function downloads via OMNI FTP.
    """
    raise NotImplementedError("Implement OMNI / SWPC download using OMNIWeb FTP API or NOAA archives.")

if __name__ == "__main__":
    print("data_ingest module. Use its functions to load OMNI or TLE data.")
