# SpaceX historical launch analysis — learning reference

An AI-assisted reproducible example using historical SpaceX launch datasets. Not independently authored assessed coursework. Use as a reference and reproduce the methods as appropriate, respecting the source course and dataset terms.

## Notebooks
1. [API fixture replay](01_API_Data_Collection.ipynb)
2. [Historical web collection](02_Historical_Web_Collection.ipynb)
3. [Data wrangling](03_Data_Wrangling.ipynb)
4. [SQLite exploratory analysis](04_SQL_Exploratory_Analysis.ipynb)
5. [Visual exploratory analysis](05_Visual_Exploratory_Analysis.ipynb)
6. [Maps and dashboard](06_Interactive_Maps_and_Dashboard.ipynb)
7. [Machine learning](07_Machine_Learning_Landing_Prediction.ipynb)

## Run
Use a compatible Python 3.12 environment. Once you have permission to use the IBM source fixtures, run:
```bash
python -m pip install -r requirements.txt
python download_fixtures.py
python run_notebooks.py
python interactive.py --serve
```
The original IBM data files are deliberately not redistributed in this public package. The download manifest names original sources and checks exact SHA-256 fingerprints; changed upstream snapshots are rejected. Session-specific IBM URLs, screenshots and private PDF are not included. Historical execution: 54 code cells in seven independent reference notebooks ran successfully; one local output path was sanitized for publication. The historical execution manifest records original and published hashes. These figures and metrics are historical recorded outputs, not claims of a new run of this package.

## Results
- 90 Falcon 9 records in the API/wrangling example; 101 records in the distinct SQL source.
- 121 numbered launch records in the historical Wikipedia extraction.
- Four classifiers trained with one 18-record holdout; each returned 83.33% test accuracy in this reference run. Small historical sample limits generalization.
- Folium maps, Dash frontend code and recorded callback tests are included. Maps require third-party tile/library availability.

## Sources
Historical JSON/CSV fixtures: IBM Skills Network (source URLs and hashes in [data/ibm_sources.json](data/ibm_sources.json)). Follow their original terms. No license to IBM materials is asserted.

Historical Wikipedia extraction: Wikipedia contributors, [List of Falcon 9 and Falcon Heavy launches, revision 1027686922](https://en.wikipedia.org/w/index.php?title=List_of_Falcon_9_and_Falcon_Heavy_launches&oldid=1027686922), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Extracted table rows were normalized and citation markers removed; the included CSV is a derivative under CC BY-SA 4.0. Extraction script included. SpaceX launch data are historical; not live.

This package has not been submitted as coursework. AI assistance is explicitly credited.
