# Data

**Source:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), quarterly
"detailed listings" files (`listings.csv.gz`), one per city and snapshot.

**Coverage:** 21 European cities and regions, four 2026 snapshots each:

| Type (from a first clustering) | Cities |
|---|---|
| Sun-and-sea islands | Crete, Mallorca, Menorca |
| Regional / countryside & mountains | Costa Brava (Girona), Trentino, Pays Basque, Bergamo |
| Warm southern cities | Rome, Athens, Seville, Malaga, Venice |
| Northern cities | Amsterdam, Copenhagen, Stockholm, Bordeaux |
| Large "work-and-stay" cities | Vienna, Munich, Lisbon, Zurich, Edinburgh |

| Snapshot | Scraped |
|---|---|
| March 2026 | 19-31 Mar 2026 |
| June 2026 | 15-30 Jun 2026 |
| September 2026 | 16-28 Sep 2026 |
| December 2026 | 1-11 Dec 2026 |

The exact scrape date of every file, and the URL pattern, are in
`code/helpers.py` (`CITIES`); `results/01_files.csv` lists every file downloaded.

**Why these 21:** every one has a priced file for all four snapshots, and
together they cover all kinds of destination. Very large regions (London, Paris,
Sicily, Puglia, Greek islands) were left out to keep the project light enough
for a 1-CPU / 4 GB workspace. Left out for missing data (checked on
20 Dec 2026 by counting priced rows in every file): the March 2026 files of
Berlin, Bologna, Brussels, Budapest, Florence, Milan, Naples, Prague, Valencia
and the Greek islands have an empty `price` column, and the December 2026 files
of Barcelona and Milan are empty placeholders. December 2025 files are not used:
those scraped in December have no prices, and the others use an older layout
without the quote dates.

The December 2026 files were not yet listed on the "Get the Data" page when
they were downloaded (20 Dec 2026), which still showed September 2026. They are
on the same file server, with the same layout, and each file can be downloaded
from its full address:

```
https://data.insideairbnb.com/<country>/<region>/<city>/<date>/data/listings.csv.gz
```

for example
https://data.insideairbnb.com/the-netherlands/north-holland/amsterdam/2026-12-01/data/listings.csv.gz.
Opening only a folder address (ending in `/data/`) gives an "Access Denied" page;
the full file address works. All 84 addresses are in `results/01_files.csv`.

**What the price is:** the nightly price Airbnb quoted for the next bookable
stay (`price_quote_checkin_date` to `price_quote_checkout_date`), usually
1-2 weeks after the scrape, for 2-4 nights.

**Currency:** prices are shown with a "$" sign but are in the local currency.
They are converted to EUR with the ECB euro reference rate, monthly average of
the scrape month (GBP, CHF, DKK, SEK; source: ECB Data
Portal, series `EXR.M.<currency>.EUR.SP00.A`, retrieved 20 Dec 2026). The rates
are written in `code/helpers.py` (`FX`).

**Licence:** Inside Airbnb data is released under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
It may be shared and adapted with attribution: data from Inside Airbnb, insideairbnb.com.

**Why the files are not in this repository:** the data are scraped from the
Airbnb website and large (84 files, about 0.6 GB compressed), so the repository
contains the code that fetches them instead. `code/01_get_data.ipynb` downloads
them into `data/raw/`, and `code/02_clean.ipynb` writes the cleaned tables to
`data/processed/`. Both folders are git-ignored.

**Cleaning (details in `code/02_clean.ipynb`, counts in `results/02_cleaning.csv`):**
of 1,036,905 listing rows, 862,425 have a price; 1,034 prices below 10 or above
5,000 EUR per night are dropped as placeholders or errors, leaving 861,391
listing-snapshots of 282,361 distinct listings.
