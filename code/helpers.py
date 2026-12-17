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
# Four quarterly scrapes per place (Dec 2025 -> Sep 2026), same listing IDs
# can be followed across them. Dates checked against data.insideairbnb.com.
QUARTERS = ["Dec25", "Mar26", "Jun26", "Sep26"]

PLACES = {
    "Mallorca": {
        "path": "spain/islas-baleares/mallorca",
        "type": "beach",
        "dates": {"Dec25": "2025-12-25", "Mar26": "2026-03-26",
                  "Jun26": "2026-06-23", "Sep26": "2026-09-19"},
    },
    "Crete": {
        "path": "greece/crete/crete",
        "type": "beach",
        "dates": {"Dec25": "2025-12-29", "Mar26": "2026-03-30",
                  "Jun26": "2026-06-29", "Sep26": "2026-09-25"},
    },
    "Florence": {
        "path": "italy/toscana/florence",
        "type": "city",
        "dates": {"Dec25": "2025-12-26", "Mar26": "2026-03-27",
                  "Jun26": "2026-06-26", "Sep26": "2026-09-19"},
    },
    "Amsterdam": {
        "path": "the-netherlands/north-holland/amsterdam",
        "type": "city",
        "dates": {"Dec25": "2025-12-12", "Mar26": "2026-03-19",
                  "Jun26": "2026-06-15", "Sep26": "2026-09-16"},
    },
}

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
    df = pd.read_csv(raw_path(place, quarter), usecols=lambda c: c in KEEP_COLS,
                     low_memory=False)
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
