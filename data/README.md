# Data

**Source:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), quarterly "detailed listings" files
(`listings.csv.gz`) for Mallorca, Crete, Florence and Amsterdam, scraped in
December 2025, March 2026, June 2026 and September 2026 (16 files). Exact URLs
and scrape dates are in `code/helpers.py` (`PLACES`).

**Licence:** Inside Airbnb data is released under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
It may be shared and adapted with attribution: data from Inside Airbnb, insideairbnb.com.

**Why the files are not in this repository:** the raw files are re-downloaded by
`code/01_get_data.ipynb` into `data/raw/` (about 120 MB compressed), and the
cleaned panel is rebuilt by `code/02_clean_panel.ipynb` into `data/processed/`.
Both folders are git-ignored so the repository stays small.
