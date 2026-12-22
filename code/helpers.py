"""Shared code for the project "What drives Airbnb prices across European cities
and seasons?" (21 cities, four 2026 snapshots).

Every notebook in code/ imports from here, so the list of cities, the snapshot
dates, the exchange rates and the cleaning / feature rules are defined once.
"""
from pathlib import Path
import json
import re
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
RESULTS = ROOT / "results"
for _p in (RAW, PROCESSED, FIGURES, RESULTS):
    _p.mkdir(parents=True, exist_ok=True)

SEED = 42
BASE_URL = "https://data.insideairbnb.com"

# ---------------------------------------------------------------- cities
# 21 European cities and regions from Inside Airbnb. They were chosen so that
#   - every city has a priced file for all four 2026 snapshots (March, June,
#     September, December), so the same listings can be followed all year, and
#   - all kinds of destination are covered: sun-and-sea islands, regional /
#     countryside and mountain areas, warm southern cities, northern cities and
#     large "work-and-stay" capitals (based on a first clustering of all 53
#     European cities by amenity shares, done while planning the project).
# Very large regions (London, Paris, Sicily, Puglia, Greek islands) were left
# out to keep the project light enough for a 1-CPU / 4 GB Nuvolos workspace.
# Excluded for missing data (checked 20 Dec 2026 by counting priced rows):
# March 2026 prices are empty for Berlin, Bologna, Brussels, Budapest, Florence,
# Milan, Naples, Prague, Valencia and the Greek islands; the December 2026 files
# of Barcelona and Milan are empty placeholders; December 2025 files are not
# used (no prices, or an older layout without quote dates).
# The December 2026 files (scraped 29 Nov - 11 Dec 2026) were not yet listed on
# insideairbnb.com/get-the-data when downloaded; they are on the same file
# server with the same layout.
# Format: name: (path on data.insideairbnb.com, currency, {snapshot: scrape date})
SNAPSHOTS = ["Mar", "Jun", "Sep", "Dec"]
SNAP_LABEL = {"Mar": "March 2026", "Jun": "June 2026", "Sep": "September 2026", "Dec": "December 2026"}

CITIES = {
    "Amsterdam": ("the-netherlands/north-holland/amsterdam", "EUR", {"Mar": "2026-03-19", "Jun": "2026-06-15", "Sep": "2026-09-16", "Dec": "2026-12-01"}),
    "Athens": ("greece/attica/athens", "EUR", {"Mar": "2026-03-30", "Jun": "2026-06-28", "Sep": "2026-09-22", "Dec": "2026-12-08"}),
    "Bergamo": ("italy/lombardia/bergamo", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-07"}),
    "Bordeaux": ("france/nouvelle-aquitaine/bordeaux", "EUR", {"Mar": "2026-03-25", "Jun": "2026-06-22", "Sep": "2026-09-17", "Dec": "2026-12-03"}),
    "Copenhagen": ("denmark/hovedstaden/copenhagen", "DKK", {"Mar": "2026-03-30", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-10"}),
    "Costa Brava": ("spain/catalonia/girona", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-11"}),
    "Crete": ("greece/crete/crete", "EUR", {"Mar": "2026-03-30", "Jun": "2026-06-29", "Sep": "2026-09-25", "Dec": "2026-12-08"}),
    "Edinburgh": ("united-kingdom/scotland/edinburgh", "GBP", {"Mar": "2026-03-26", "Jun": "2026-06-23", "Sep": "2026-09-19", "Dec": "2026-12-03"}),
    "Lisbon": ("portugal/lisbon/lisbon", "EUR", {"Mar": "2026-03-26", "Jun": "2026-06-23", "Sep": "2026-09-19", "Dec": "2026-12-04"}),
    "Malaga": ("spain/andalucía/malaga", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-28", "Dec": "2026-12-11"}),
    "Mallorca": ("spain/islas-baleares/mallorca", "EUR", {"Mar": "2026-03-26", "Jun": "2026-06-23", "Sep": "2026-09-19", "Dec": "2026-12-04"}),
    "Menorca": ("spain/islas-baleares/menorca", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-28", "Dec": "2026-12-07"}),
    "Munich": ("germany/bv/munich", "EUR", {"Mar": "2026-03-30", "Jun": "2026-06-29", "Sep": "2026-09-23", "Dec": "2026-12-06"}),
    "Pays Basque": ("france/pyrénées-atlantiques/pays-basque", "EUR", {"Mar": "2026-03-26", "Jun": "2026-06-23", "Sep": "2026-09-19", "Dec": "2026-12-04"}),
    "Rome": ("italy/lazio/rome", "EUR", {"Mar": "2026-03-24", "Jun": "2026-06-20", "Sep": "2026-09-17", "Dec": "2026-12-05"}),
    "Seville": ("spain/andalucía/sevilla", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-07"}),
    "Stockholm": ("sweden/stockholms-län/stockholm", "SEK", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-06"}),
    "Trentino": ("italy/trentino-alto-adige-südtirol/trentino", "EUR", {"Mar": "2026-03-31", "Jun": "2026-06-30", "Sep": "2026-09-28", "Dec": "2026-12-11"}),
    "Venice": ("italy/veneto/venice", "EUR", {"Mar": "2026-03-19", "Jun": "2026-06-15", "Sep": "2026-09-16", "Dec": "2026-12-01"}),
    "Vienna": ("austria/vienna/vienna", "EUR", {"Mar": "2026-03-24", "Jun": "2026-06-20", "Sep": "2026-09-17", "Dec": "2026-12-02"}),
    "Zurich": ("switzerland/zürich/zurich", "CHF", {"Mar": "2026-03-30", "Jun": "2026-06-30", "Sep": "2026-09-25", "Dec": "2026-12-06"}),
}


def snapshots_of(city):
    """Snapshots with prices for a city, in time order."""
    return [s for s in SNAPSHOTS if s in CITIES[city][2]]


def scrape_date(city, snap):
    return CITIES[city][2][snap]

# ---------------------------------------------------------------- exchange rates
# Inside Airbnb shows every price with a "$" sign, but the amount is in the
# local currency (e.g. an Edinburgh median of 230 is pounds, a Copenhagen median
# of 1,700 is Danish kroner). Prices are converted to EUR with the ECB euro reference
# rate (units of currency per 1 EUR), monthly average for the scrape month;
# December 2026 is the average of 1-18 Dec 2026. Source: ECB Data Portal,
# series EXR.M.<CUR>.EUR.SP00.A, retrieved 20 Dec 2026.
FX = {
    "GBP": {"2026-03": 0.8663, "2026-06": 0.8637, "2026-08": 0.8561, "2026-09": 0.8581, "2026-11": 0.8353, "2026-12": 0.8356},
    "CHF": {"2026-03": 0.9094, "2026-06": 0.9205, "2026-08": 0.9362, "2026-09": 0.9430, "2026-11": 0.9195, "2026-12": 0.9274},
    "DKK": {"2026-03": 7.4717, "2026-06": 7.4744, "2026-08": 7.4755, "2026-09": 7.4752, "2026-11": 7.4746, "2026-12": 7.4745},
    "SEK": {"2026-03": 10.7614, "2026-06": 10.9548, "2026-08": 11.0232, "2026-09": 11.2329, "2026-11": 11.1017, "2026-12": 11.2678},
}


def eur_rate(currency, date):
    """Units of `currency` per EUR in the month of `date` (1.0 for EUR)."""
    return 1.0 if currency == "EUR" else FX[currency][date[:7]]

# ---------------------------------------------------------------- download
def slug(city):
    return CITIES[city][0].split("/")[-1]


def file_url(city, snap):
    path, _, dates = CITIES[city]
    return f"{BASE_URL}/{path}/{dates[snap]}/data/listings.csv.gz"


def raw_path(city, snap):
    return RAW / f"{slug(city)}_{snap}.csv.gz"


def download(city, snap, overwrite=False):
    """Download one listings file into data/raw/ (skipped if already there)."""
    dest = raw_path(city, snap)
    if dest.exists() and dest.stat().st_size > 10_000 and not overwrite:
        return dest
    url = urllib.parse.quote(file_url(city, snap), safe=":/")
    req = urllib.request.Request(url, headers={"User-Agent": "ada-course-project"})
    tmp = dest.with_suffix(".part")
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    tmp.rename(dest)
    return dest

# ---------------------------------------------------------------- amenities
# Each listing has a JSON list of free-text amenities ("Private outdoor pool -
# available all year", "Sea view", ...). They are mapped to the flags below by
# regular expressions on the lower-cased text; a listing has the flag if any of
# its amenities matches.
AMENITY_FLAGS = {
    # leisure and outdoor
    "pool": r"\bpool\b(?! table)",
    "hot_tub": r"hot tub|jacuzzi",
    "sauna": r"\bsauna\b",
    "gym": r"\bgym\b",
    "bbq": r"\bbbq\b|barbecue",
    "sun_loungers": r"sun loungers",
    "outdoor_dining": r"outdoor dining area",
    "outdoor_furniture": r"outdoor furniture",
    "outdoor_shower": r"outdoor shower",
    "backyard": r"backyard",
    "balcony": r"patio or balcony|\bbalcony\b",
    # views and water
    "sea_view": r"sea view|ocean view|beach view|bay view",
    "beach_access": r"beach access|beachfront",
    "waterfront": r"waterfront",
    "lake_access": r"lake access",
    "mountain_view": r"mountain view",
    "garden_view": r"garden view",
    "city_view": r"city skyline view",
    # climate
    "air_conditioning": r"air conditioning|\bac\b",
    "fans": r"portable fans|ceiling fan",
    "fireplace": r"fireplace",
    "heating": r"heating",
    "mosquito_net": r"mosquito net",
    # building and access
    "elevator": r"elevator",
    "free_parking": r"free parking|free street parking|free driveway",
    "paid_parking": r"paid parking|paid street parking",
    "ev_charger": r"ev charger",
    "private_entrance": r"private entrance",
    "single_level": r"single level home",
    "self_checkin": r"self check-in",
    "host_greets": r"host greets you",
    "luggage_dropoff": r"luggage dropoff",
    # work and long stays
    "workspace": r"dedicated workspace",
    "ethernet": r"ethernet",
    "long_term": r"long term stays allowed",
    # families and pets
    "crib": r"\bcrib\b|travel crib|pack .n play",
    "high_chair": r"high chair",
    "children_items": r"children",
    "pets_allowed": r"pets allowed",
    # home comfort
    "kitchen": r"\bkitchen\b",
    "dishwasher": r"dishwasher",
    "washer": r"\bwasher\b",
    "dryer": r"^(free |paid )?dryer",
    "coffee_maker": r"coffee maker|espresso|nespresso",
    "tv": r"\btv\b",
    "bathtub": r"bathtub",
    "bidet": r"\bbidet\b",
    # safety
    "smoke_alarm": r"smoke alarm",
    "co_alarm": r"carbon monoxide alarm",
    "first_aid": r"first aid kit",
}
_AMENITY_RE = {k: re.compile(v) for k, v in AMENITY_FLAGS.items()}


def amenity_flags(amenities):
    """Series of JSON amenity lists -> DataFrame of 0/1 flags + n_amenities.

    Each distinct amenity text is matched once, so this is fast even for
    60,000 listings with 40 amenities each.
    """
    lists = amenities.map(lambda s: json.loads(s) if isinstance(s, str) else [])
    long = lists.explode().dropna().astype(str).str.lower()
    vocab = pd.Series(long.unique())
    hits = pd.DataFrame({k: vocab.map(lambda a, r=r: bool(r.search(a))) for k, r in _AMENITY_RE.items()})
    hits.index = vocab
    per_row = hits.loc[long.values].set_axis(long.index)
    flags = per_row.groupby(level=0).max().reindex(amenities.index, fill_value=False).astype("int8")
    flags = flags.add_prefix("am_")
    flags["n_amenities"] = lists.map(len).astype("int16")
    return flags

# ---------------------------------------------------------------- location
def local_density(lat, lon, radius_km=1.0):
    """Number of other listings of the same city within `radius_km`."""
    from sklearn.neighbors import BallTree
    X = np.radians(np.c_[lat, lon])
    tree = BallTree(X, metric="haversine")
    return tree.query_radius(X, r=radius_km / 6371.0, count_only=True) - 1


def km_between(lat, lon, lat0, lon0):
    lat, lon, lat0, lon0 = map(np.radians, (lat, lon, lat0, lon0))
    a = np.sin((lat - lat0) / 2) ** 2 + np.cos(lat) * np.cos(lat0) * np.sin((lon - lon0) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))

# ---------------------------------------------------------------- features
USE_COLS = [
    "id", "host_id", "last_scraped", "neighbourhood_cleansed", "latitude", "longitude",
    "property_type", "room_type", "accommodates", "bathrooms", "bathrooms_text",
    "bedrooms", "beds", "amenities", "price", "price_quote_checkin_date",
    "price_quote_checkout_date", "minimum_nights", "maximum_nights",
    "availability_30", "availability_365", "number_of_reviews",
    "number_of_reviews_ltm", "reviews_per_month", "first_review", "last_review",
    "review_scores_rating", "review_scores_accuracy", "review_scores_cleanliness",
    "review_scores_checkin", "review_scores_communication",
    "review_scores_location", "review_scores_value", "host_is_superhost",
    "host_identity_verified", "host_has_profile_pic", "hosts_time_as_host_years",
    "calculated_host_listings_count", "estimated_occupancy_l365d", "license",
]


def parse_price(s):
    """'$1,234.00' -> 1234.0 (local currency)."""
    return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.]", "", regex=True), errors="coerce")


def property_group(property_type, room_type):
    """Group ~100 Airbnb property types into 7 groups."""
    pt = property_type.fillna("").str.lower()
    g = pd.Series("other", index=pt.index)
    entire = room_type.eq("Entire home/apt")
    g[entire & pt.str.contains("rental unit|condo|loft|serviced apartment|apartment")] = "entire apartment"
    g[entire & pt.str.contains("villa|house|home|cottage|chalet|bungalow|farm|cabin|townhouse")] = "entire house/villa"
    g[pt.str.contains("hotel|hostel|aparthotel|resort")] = "hotel-like"
    g[pt.str.contains("bed and breakfast|guest suite|guesthouse")] = "b&b / guesthouse"
    g[room_type.eq("Private room") & g.eq("other")] = "private room"
    g[room_type.eq("Shared room")] = "shared room"
    return g


def build_features(city, snap):
    """Read one raw file and return one row per listing with the price in EUR
    and all model features. Rows without a price are kept (price_eur = NaN) so
    the notebooks can report how many were dropped."""
    _, currency, dates = CITIES[city]
    d = pd.read_csv(raw_path(city, snap), usecols=lambda c: c in USE_COLS,
                    dtype={"id": str, "host_id": str}, low_memory=False)
    out = pd.DataFrame({"id": d["id"], "host_id": d["host_id"], "city": city, "snapshot": snap})
    scraped = pd.to_datetime(d["last_scraped"], errors="coerce")
    out["scrape_date"] = scraped
    out["neighbourhood"] = d["neighbourhood_cleansed"]
    out["latitude"], out["longitude"] = d["latitude"], d["longitude"]

    # price: local currency -> EUR
    out["price_local"] = parse_price(d["price"])
    out["price_eur"] = out["price_local"] / eur_rate(currency, dates[snap])

    # size
    out["accommodates"] = pd.to_numeric(d["accommodates"], errors="coerce")
    out["bedrooms"] = pd.to_numeric(d["bedrooms"], errors="coerce")
    out["beds"] = pd.to_numeric(d["beds"], errors="coerce")
    baths_txt = d["bathrooms_text"].fillna("").str.lower()
    out["bathrooms"] = pd.to_numeric(d["bathrooms"], errors="coerce").fillna(
        pd.to_numeric(baths_txt.str.extract(r"([\d.]+)")[0], errors="coerce"))
    out.loc[baths_txt.str.contains("half-bath") & out["bathrooms"].isna(), "bathrooms"] = 0.5
    out["bath_shared"] = baths_txt.str.contains("shared").astype("int8")

    # type
    out["room_type"] = d["room_type"]
    out["property_group"] = property_group(d["property_type"], d["room_type"])

    # booking rules and availability
    out["minimum_nights"] = pd.to_numeric(d["minimum_nights"], errors="coerce").clip(upper=365)
    out["maximum_nights"] = pd.to_numeric(d["maximum_nights"], errors="coerce").clip(upper=1125)
    out["availability_30"] = pd.to_numeric(d["availability_30"], errors="coerce")
    out["availability_365"] = pd.to_numeric(d["availability_365"], errors="coerce")
    checkin = pd.to_datetime(d["price_quote_checkin_date"], errors="coerce")
    checkout = pd.to_datetime(d["price_quote_checkout_date"], errors="coerce")
    out["quote_checkin"] = checkin
    out["lead_days"] = (checkin - scraped).dt.days        # days until the next bookable stay
    out["quote_nights"] = (checkout - checkin).dt.days    # length of the quoted stay
    out["has_license"] = d["license"].notna().astype("int8")

    # reviews
    for c in ["number_of_reviews", "number_of_reviews_ltm", "reviews_per_month",
              "review_scores_rating", "review_scores_accuracy", "review_scores_cleanliness",
              "review_scores_checkin", "review_scores_communication",
              "review_scores_location", "review_scores_value", "estimated_occupancy_l365d"]:
        out[c] = pd.to_numeric(d[c], errors="coerce")
    out["reviews_per_month"] = out["reviews_per_month"].fillna(0)
    out["days_since_last_review"] = (scraped - pd.to_datetime(d["last_review"], errors="coerce")).dt.days
    out["days_since_first_review"] = (scraped - pd.to_datetime(d["first_review"], errors="coerce")).dt.days

    # host
    out["superhost"] = d["host_is_superhost"].eq("t").astype("int8")
    out["host_verified"] = d["host_identity_verified"].eq("t").astype("int8")
    out["host_has_pic"] = d["host_has_profile_pic"].eq("t").astype("int8")
    out["host_years"] = pd.to_numeric(d["hosts_time_as_host_years"], errors="coerce")
    out["host_listings"] = pd.to_numeric(d["calculated_host_listings_count"], errors="coerce")

    # location within the city: how many listings are within 1 km, relative to
    # the busiest spot of the city, and the distance to that spot
    ok = d["latitude"].notna() & d["longitude"].notna()
    dens = pd.Series(np.nan, index=d.index)
    dens[ok] = local_density(d.loc[ok, "latitude"].values, d.loc[ok, "longitude"].values)
    out["density_1km"] = dens
    out["density_rel"] = dens / dens.max()
    top = dens.idxmax()
    out["km_to_hotspot"] = km_between(d["latitude"], d["longitude"], d.at[top, "latitude"], d.at[top, "longitude"])

    # amenities
    out = out.join(amenity_flags(d["amenities"]))
    return out

# ---------------------------------------------------------------- cleaning
PRICE_MIN, PRICE_MAX = 10, 5000   # EUR per night; outside = placeholder or error


def clean(df):
    """Keep listings with a usable price. Returns (clean_df, counts)."""
    counts = {"rows": len(df), "priced": int(df["price_eur"].notna().sum())}
    p = df[df["price_eur"].notna()]
    bad_price = ~p["price_eur"].between(PRICE_MIN, PRICE_MAX)
    bad_size = ~(p["accommodates"] >= 1)
    p = p[~bad_price & ~bad_size].drop_duplicates("id")
    counts.update(dropped_price=int(bad_price.sum()), dropped_size=int((bad_size & ~bad_price).sum()),
                  kept=len(p))
    p = p.assign(log_price=np.log(p["price_eur"]))
    # float32 halves the memory use (enough precision for every feature)
    f64 = p.select_dtypes("float64").columns
    p[f64] = p[f64].astype("float32")
    return p, counts


MAX_PER_CITY = 2000   # listings per city used by the price models (keeps runs light on 1 CPU / 4 GB)


def sample_per_city(df, n=MAX_PER_CITY, seed=SEED):
    """Random sample of at most n listings per city (all listings if fewer)."""
    import warnings
    with warnings.catch_warnings():   # pandas >= 2.2 warns about groupby.apply; the result is the same
        warnings.simplefilter("ignore", FutureWarning)
        return (df.groupby("city", group_keys=False)
                  .apply(lambda g: g.sample(min(n, len(g)), random_state=seed))
                  .reset_index(drop=True))

# ---------------------------------------------------------------- model features
CAT_FEATURES = ["room_type", "property_group"]
NUM_FEATURES = [
    "accommodates", "bedrooms", "beds", "bathrooms", "bath_shared",
    "minimum_nights", "maximum_nights", "availability_30", "availability_365",
    "lead_days", "quote_nights", "has_license",
    "number_of_reviews", "number_of_reviews_ltm", "reviews_per_month",
    "review_scores_rating", "review_scores_accuracy", "review_scores_cleanliness",
    "review_scores_checkin", "review_scores_communication", "review_scores_location",
    "review_scores_value", "estimated_occupancy_l365d",
    "days_since_last_review", "days_since_first_review",
    "superhost", "host_verified", "host_has_pic", "host_years", "host_listings",
    "density_1km", "density_rel", "km_to_hotspot", "n_amenities",
] + ["am_" + k for k in AMENITY_FLAGS]

# Families used to summarise feature importance
FAMILY = {
    **{c: "size" for c in ["accommodates", "bedrooms", "beds", "bathrooms", "bath_shared"]},
    **{c: "property type" for c in CAT_FEATURES},
    **{c: "booking rules & availability" for c in ["minimum_nights", "maximum_nights", "availability_30",
                                                   "availability_365", "lead_days", "quote_nights", "has_license"]},
    **{c: "reviews" for c in ["number_of_reviews", "number_of_reviews_ltm", "reviews_per_month",
                              "estimated_occupancy_l365d", "days_since_last_review", "days_since_first_review"]},
    **{c: "guest ratings" for c in NUM_FEATURES if c.startswith("review_scores")},
    **{c: "host" for c in ["superhost", "host_verified", "host_has_pic", "host_years", "host_listings"]},
    **{c: "location" for c in ["density_1km", "density_rel", "km_to_hotspot"]},
    **{c: "amenities" for c in ["n_amenities"] + ["am_" + k for k in AMENITY_FLAGS]},
}


def load_snapshot(snap, cities=None):
    """Cleaned listings of one snapshot (written by 02_clean), optionally some cities only."""
    df = pd.read_parquet(PROCESSED / f"listings_{snap}.parquet")
    return df if cities is None else df[df["city"].isin(cities)]


# ---------------------------------------------------------------- destination clusters
# Written by 03_model_clusters; read by 04, 05 and 06.
CLUSTER_ORDER = ["Island resorts", "Regional getaways", "Warm southern cities", "Northern & central cities"]
CLUSTER_COLORS = dict(zip(CLUSTER_ORDER, ["#1b9e77", "#7570b3", "#d95f02", "#386cb0"]))


def load_clusters():
    """City -> destination cluster (Series), from results/03_city_clusters.csv."""
    return pd.read_csv(RESULTS / "03_city_clusters.csv", index_col="city")["cluster"]


def cities_by_cluster(clusters):
    """Cities ordered by cluster, then alphabetically (used for tables and figures)."""
    return [c for k in CLUSTER_ORDER for c in sorted(clusters.index[clusters == k])]


def savefig(fig, name):
    """Save a figure to figures/ as PNG (used by 06_figures)."""
    fig.savefig(FIGURES / f"{name}.png", dpi=200, bbox_inches="tight")
