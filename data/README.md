# Data

**Source:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), quarterly "detailed listings" files
(`listings.csv.gz`):

| Place | Type | Sep 2025 | Mar 2026 | Jun 2026 | Sep 2026 |
|---|---|---|---|---|---|
| Mallorca | beach island | 2025-09-21 | 2026-03-26 | 2026-06-23 | 2026-09-19 |
| Crete | beach island | 2025-09-28 | 2026-03-30 | 2026-06-29 | 2026-09-25 |
| Venice | city | not published | 2026-03-19 | 2026-06-15 | 2026-09-16 |
| Amsterdam | city | 2025-09-11 | 2026-03-19 | 2026-06-15 | 2026-09-16 |

Exact URLs are built in `code/helpers.py` (`PLACES`).

**Snapshots not used, and why:** the December 2025 scrapes of all these places
(and Florence's March 2026 scrape) are published but their `price` column is
empty, so they cannot be used to study prices. This was checked on 17 December
2026 by counting priced rows in every file. Florence was therefore replaced by
Venice, the other Italian art city with three priced 2026 snapshots.

**Licence:** Inside Airbnb data is released under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
It may be shared and adapted with attribution: data from Inside Airbnb, insideairbnb.com.

**Why the files are not in this repository:** the raw files are re-downloaded by
`code/01_get_data.ipynb` into `data/raw/` (about 120 MB compressed), and the
cleaned panel is rebuilt by `code/02_clean_panel.ipynb` into `data/processed/`.
Both folders are git-ignored so the repository stays small.
