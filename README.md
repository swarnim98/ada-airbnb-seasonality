# What drives Airbnb prices across European cities and seasons?

Semester project, Advanced Data Analytics, HEC Lausanne (UNIL), Autumn 2026.
Author: **Swarnima Dhabriya**

## Research question
What drives Airbnb listing prices, do these drivers hold across European cities,
and how do prices move through the seasons?

The project uses 21 European cities and regions from Inside Airbnb (islands,
regional and mountain areas, warm southern cities, northern cities, capitals),
each with four 2026 snapshots (March, June, September, December), so the same
listings can be followed through the year.

## Plan
| Step | Question | Notebook | Status |
|---|---|---|---|
| Data | Download, convert prices to EUR, clean, build features | `code/01_data.ipynb` | done |
| 1 | One price model for all cities: which drivers matter, and do they hold in cities the model has not seen? | `code/02_global_model.ipynb` | done |
| 2 | Which types of destination exist? Cluster cities by the amenities their listings offer | `code/03_city_clusters.ipynb` | done |
| 3 | Does a model per destination cluster predict better than one global model? Do drivers differ by cluster? | `code/04_cluster_models.ipynb` | done |
| 4 | Seasonality: same listings across March, June, September, December, by destination cluster | `code/05_seasonality.ipynb` | done |
| 5 | Which listings raise prices most in peak season? Classifier judged by AUC on unseen hosts | `code/06_seasonal_raisers.ipynb` | done |

The first version of the project (four places, seasonality only) is kept in
`archive/v1_four_places/` for reference.

## Repository contents
| Path | What it is |
|---|---|
| `code/helpers.py` | The 21 cities and snapshot dates, exchange rates, download, cleaning and feature rules |
| `code/01_data.ipynb` | Downloads 84 Inside Airbnb files into `data/raw/`, writes cleaned tables to `data/processed/` |
| `code/02_global_model.ipynb` | Step 1: ridge, random forest and gradient boosting; known vs unseen cities; drivers |
| `code/03_city_clusters.ipynb` | Step 2: PCA, k-means, Ward and Gaussian mixture clustering of the 21 cities into 4 destination types |
| `code/04_cluster_models.ipynb` | Step 3: leave-one-city-out test of global vs cluster models; drivers and amenity premiums by cluster |
| `code/05_seasonality.ipynb` | Step 4: fixed-effects panel regression of same-listing prices by season; permutation test of clusters |
| `code/06_seasonal_raisers.ipynb` | Step 5: logistic regression and gradient-boosting classifier of strong seasonal raisers, split by host |
| `results/` | Result tables (CSV) written by the notebooks |
| `figures/` | Figures written by the notebooks |
| `data/README.md` | Data source, snapshots used, currency conversion, licence |
| `paper/` | The paper |
| `recording.md` | Link to the ~15-minute recording |

## How to reproduce
```bash
pip install -r requirements.txt
cd code
# run the notebooks in order, each top to bottom: 01_data -> 02_global_model -> 03_city_clusters -> 04_cluster_models -> 05_seasonality -> 06_seasonal_raisers
```
Each notebook reads only files written by earlier notebooks. `01_data` needs
internet access and about 1 GB of disk space.

**Run time and memory** (designed for a 1-CPU / 4 GB Nuvolos workspace;
measured on a laptop limited to one thread):

| Notebook | Run time | Peak memory |
|---|---|---|
| `01_data` | about 1.5 min once the 84 files (0.6 GB) are downloaded; downloading adds 5-20 min | 1.1 GB |
| `02_global_model` | about 10.5 min (expect 15-25 min on Nuvolos) | 0.75 GB |
| `03_city_clusters` | under 1 min | 0.5 GB |
| `04_cluster_models` | about 9 min (expect 15-20 min on Nuvolos) | 0.7 GB |
| `05_seasonality` | under 1 min | 0.7 GB |
| `06_seasonal_raisers` | about 2 min (expect 3-5 min on Nuvolos) | 1.0 GB |

## Data
Inside Airbnb, CC BY 4.0. See [`data/README.md`](data/README.md).

## Use of AI tools
Declared in the appendix of the paper.
