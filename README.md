# What drives Airbnb prices across European cities and seasons?

Semester project, Advanced Data Analytics, HEC Lausanne (UNIL), Autumn 2026.
Author: Swarnima Dhabriya

## What the project does
It asks what drives Airbnb listing prices, and whether these drivers hold
across cities and seasons, using Inside Airbnb data for 21 European cities
and regions, each observed in March, June, September and December 2026.
The cities are first grouped into destination types by the amenities their
listings offer (PCA, k-means); price models (ridge regression, gradient
boosting) then test whether the drivers of a listing's price relative to its
city transfer to cities and seasons they were not trained on; finally, the same
listings are followed through the year to compare seasonal price patterns
between destination types (fixed-effects regression, permutation test).

## How to reproduce
```bash
pip install -r requirements.txt
```
The versions are pinned (Python 3.12). Other versions can shift a few numbers
slightly (about 0.01 in R2), so the exact numbers in the paper need these
versions. `01_get_data` needs internet access to data.insideairbnb.com.

Then run the notebooks in `code/` in order, each top to bottom (Restart Kernel
and Run All):

| Notebook | What it does | Run time (1 CPU) | Peak memory |
|---|---|---|---|
| `01_get_data` | downloads the 84 Inside Airbnb files to `data/raw/` | 5-20 min (download) | 0.1 GB |
| `02_clean` | prices to EUR, cleaning, features, data exploration | about 1.5 min | 0.9 GB |
| `03_model_clusters` | destination types: PCA, k-means, Ward, stability and PCA checks | under 1 min | 0.3 GB |
| `04_model_prices` | ridge vs gradient boosting; known and unseen cities; drivers; global vs cluster models; amenity premiums; other seasons | about 18 min (30 min on Nuvolos) | 0.5 GB |
| `05_model_seasonality` | same-listing seasonal index (fixed effects, bootstrap), permutation test | under 1 min | 0.6 GB |
| `06_figures` | draws every figure from the tables in `results/` | under 1 min | 0.3 GB |

Each notebook reads only what earlier notebooks saved. Shared code (cities,
exchange rates, download, cleaning and feature rules, cluster names) is in
`code/helpers.py`. All results were produced on the course's Nuvolos workspace
(1 CPU, 4 GB) with the package versions in `requirements.txt`.

## Repository contents
| Path | What it is |
|---|---|
| `paper.pdf` | the paper |
| `paper/paper.tex` | LaTeX source of the paper |
| `code/` | the six notebooks and `helpers.py` |
| `data/README.md` | data source, files used, cleaning, licence |
| `results/` | every result table (CSV), named after the notebook that wrote it |
| `figures/` | every figure (PNG), drawn by `06_figures` |
| `recording.md` | link to the ~15-minute recording |

## Data
Inside Airbnb (insideairbnb.com), licence CC BY 4.0. The data are not stored
here; `01_get_data` downloads them. See [`data/README.md`](data/README.md).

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

## Use of AI tools
Declared in the appendix of the paper.
