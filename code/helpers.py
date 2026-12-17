"""Shared code for the Airbnb seasonality project.

Every notebook in code/ imports from here, so paths, places and cleaning
rules are defined once.
"""
from pathlib import Path
import json
import urllib.request

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
for _p in (RAW, PROCESSED, FIGURES):
    _p.mkdir(parents=True, exist_ok=True)

SEED = 42
BASE_URL = "https://data.insideairbnb.com"

# ---------------------------------------------------------------- places
# Quarterly scrapes whose `price` column is filled. Checked against
# data.insideairbnb.com on 17 Dec 2026: every December 2025 scrape (and
# Florence March 2026) has an empty price column, so they are not used.
#   CORE  : the three 2026 snapshots every place has -> the seasonal index
#   BASE  : March 2026, the low-season reference
#   Sep25 : same month one year earlier (not available for Venice), used to
#           separate seasonal pricing from a general year-on-year price rise
QUARTERS = ["Sep25", "Mar26", "Jun26", "Sep26"]
CORE = ["Mar26", "Jun26", "Sep26"]
BASE = "Mar26"
QLABEL = {"Sep25": "Sep 2025", "Mar26": "Mar 2026", "Jun26": "Jun 2026", "Sep26": "Sep 2026"}

PLACES = {
    "Mallorca": {
        "path": "spain/islas-baleares/mallorca",
        "type": "beach",
        "dates": {"Sep25": "2025-09-21", "Mar26": "2026-03-26",
                  "Jun26": "2026-06-23", "Sep26": "2026-09-19"},
    },
    "Crete": {
        "path": "greece/crete/crete",
        "type": "beach",
        "dates": {"Sep25": "2025-09-28", "Mar26": "2026-03-30",
                  "Jun26": "2026-06-29", "Sep26": "2026-09-25"},
    },
    "Venice": {
        "path": "italy/veneto/venice",
        "type": "city",
        "dates": {"Mar26": "2026-03-19", "Jun26": "2026-06-15", "Sep26": "2026-09-16"},
    },
    "Amsterdam": {
        "path": "the-netherlands/north-holland/amsterdam",
        "type": "city",
        "dates": {"Sep25": "2025-09-11", "Mar26": "2026-03-19",
                  "Jun26": "2026-06-15", "Sep26": "2026-09-16"},
    },
}


def quarters_of(place):
    """Quarters available for a place, in time order."""
    return [q for q in QUARTERS if q in PLACES[place]["dates"]]

# ---------------------------------------------------------------- download
def file_url(place, quarter, kind="listings"):
    """URL of one Inside Airbnb file. kind: 'listings' or 'calendar'."""
    p = PLACES[place]
    return f"{BASE_URL}/{p['path']}/{p['dates'][quarter]}/data/{kind}.csv.gz"


def raw_path(place, quarter, kind="listings"):
    return RAW / f"{place}_{quarter}_{kind}.csv.gz"


def download(place, quarter, kind="listings", overwrite=False):
    """Download one file into data/raw/ (skipped if already there)."""
    dest = raw_path(place, quarter, kind)
    if dest.exists() and not overwrite:
        return dest
    req = urllib.request.Request(file_url(place, quarter, kind),
                                 headers={"User-Agent": "ada-course-project"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest

# ---------------------------------------------------------------- loading
KEEP_COLS = [
    "id", "last_scraped", "host_id", "host_since", "host_is_superhost",
    "host_listings_count", "host_total_listings_count",
    "host_response_rate", "host_acceptance_rate", "host_identity_verified",
    "neighbourhood_cleansed", "latitude", "longitude",
    "property_type", "room_type", "accommodates", "bathrooms",
    "bathrooms_text", "bedrooms", "beds", "amenities", "price",
    "minimum_nights", "maximum_nights", "availability_30",
    "availability_60", "availability_90", "availability_365",
    "number_of_reviews", "number_of_reviews_ltm", "first_review",
    "last_review", "review_scores_rating", "review_scores_accuracy",
    "review_scores_cleanliness", "review_scores_checkin",
    "review_scores_communication", "review_scores_location",
    "review_scores_value", "instant_bookable",
    "calculated_host_listings_count", "reviews_per_month", "license",
]


def load_listings(place, quarter):
    """Read one listings file, keeping only the columns used in the project."""
    # ids are read as text: they are 18-19 digit numbers that lose precision as floats
    df = pd.read_csv(raw_path(place, quarter), usecols=lambda c: c in KEEP_COLS,
                     dtype={"id": str, "host_id": str}, low_memory=False)
    df["place"] = place
    df["place_type"] = PLACES[place]["type"]
    df["quarter"] = quarter
    return df

# ---------------------------------------------------------------- cleaning
def parse_price(s):
    """'$1,234.00' -> 1234.0 (quotes are in local currency, EUR here)."""
    return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.]", "", regex=True),
                         errors="coerce")


def parse_pct(s):
    """'95%' -> 0.95"""
    return pd.to_numeric(s.astype(str).str.rstrip("%"), errors="coerce") / 100


def parse_bool(s):
    return s.map({"t": 1, "f": 0})


def n_amenities(s):
    return s.apply(lambda x: len(json.loads(x)) if isinstance(x, str) else np.nan)


def baths_from_text(s):
    return s.astype(str).str.extract(r"([\d.]+)")[0].astype(float)


def savefig(fig, name):
    """Save a figure to figures/ as PNG (used by every notebook)."""
    fig.savefig(FIGURES / f"{name}.png", dpi=200, bbox_inches="tight")
