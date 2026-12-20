# Data Provenance

## Source
This project uses **synthetic data generated in code** — it is not real customer, employer or commercial data. No real organisation's data was used.

## How the data was generated
- Generator: `pipeline.py`, section 1 ("Generate synthetic transactions").
- Random seed: `numpy.random.default_rng(42)` — fixed seed, so anyone re-running the script generates the identical dataset.
- Base size: 20,000 synthetic transactions (Jan 2025–Nov 2026), channels Online/In-store/Partner, UK regions, product categories, quantity, unit price, status.
- Deliberate data-quality faults injected so the validation layer can be tested:
  - 60 rows with negative unit prices
  - 50 duplicated rows appended
  - 80 rows with missing region
- Raw file: `data/transactions_raw.csv` — 20,050 rows.

## Verification (checksums)
SHA-256 of the committed files:
- `data/transactions_raw.csv` (20,050 rows): `94c8e0c49a09318b9a9d2e444259b029302eccc312205f211ef9de90463aba1c`
- `output/transactions_clean.csv` (19,940 rows): `05a0a5aa45283e2ccc4d0fc973d3dddd00ba0e836ac601d288cee1ddaf807e5e`
- `output/kpi_monthly.csv` (23 months): `3ebc0a54f33559897b24916d551919fa82cb28646ac1ed18376c748979bff06f`

## Reproduce it
```bash
pip install pandas numpy
python pipeline.py
```
The script regenerates the raw data from the seed, applies the data-quality rules, writes the clean layer, KPI table, data-quality log and HTML report, and prints row counts that reconcile raw → clean (20,050 → 19,940, 190 issues logged).

## Data dictionary
See `data_dictionary.csv` for every column, type and allowed values.
