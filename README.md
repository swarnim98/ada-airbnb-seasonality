# Do Airbnb hosts price the tourist season?

Semester project, Advanced Data Analytics, HEC Lausanne (UNIL), Autumn 2026.
Author: **Swarnima Dhabriya**

## Research question
Do hosts raise prices in the tourist season, by how much, does this differ
between beach/island destinations (Mallorca, Crete) and cities (Venice,
Amsterdam), and which kinds of listings and hosts raise prices most?

The same listing is followed across quarterly snapshots (Mar, Jun and Sep 2026,
plus Sep 2025 to separate seasonality from yearly price drift) using its Airbnb listing ID.

## Repository contents
| Path | What it is |
|---|---|
| `paper/paper.pdf` | The paper (SIAM template) |
| `recording.md` | Link to the ~15-minute recording |
| `code/helpers.py` | Shared paths, place list, download and cleaning functions |
| `code/01_get_data.ipynb` | Downloads the 15 Inside Airbnb files into `data/raw/` |
| `code/02_clean_panel.ipynb` | Cleans and matches listings across quarters → `data/processed/` |
| `code/03_seasonality.ipynb` | Within-listing seasonal price index, ridge regression |
| `code/04_pca_models.ipynb` | PCA and PCR; ridge vs random forest vs gradient boosting; transfer between places |
| `code/05_clusters.ipynb` | k-means clustering of listings' 2026 price paths, checked with a Gaussian mixture |
| `data/README.md` | Data source and licence |
| `figures/` | Every figure in the paper, produced by the notebooks |

## How to reproduce
```bash
pip install -r requirements.txt
cd code
# run the notebooks in order, each top to bottom:
# 01_get_data -> 02_clean_panel -> 03_seasonality -> 04_pca_models -> 05_clusters
```
Each stage reads only the files written by earlier stages, so any stage can be
re-run on its own once the earlier ones have run once.

**Run time and resources:** to be measured on the course Nuvolos workspace
(standard instance, no GPU). Internet access is needed for stage 01.

## Data
Inside Airbnb, CC BY 4.0. See [`data/README.md`](data/README.md).

## Use of AI tools
Declared in the appendix of the paper.
