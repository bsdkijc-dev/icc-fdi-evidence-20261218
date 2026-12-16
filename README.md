# Causal Evidence on International Commercial Courts (ICCs), FDI, and Welfare

Open, verifiable evidence repository and dataset examining whether the Singapore International Commercial Court (SICC) and peer international commercial courts (DIFC, ADGM, QICDRC, AIFC, CICC, NCC, Paris, Germany, London) increase foreign direct investment (FDI), domestic welfare, or global welfare.

## Research Questions & Core Findings

- **Q1 (ICCs & FDI):** **No causal evidence found.** Zero studies (`CAUSAL = 0`) causally demonstrate that the SICC or any other ICC increases FDI. Available ICC literature is `DESCRIPTIVE` (caseloads, surveys, doctrinal comparisons) or `CLAIM` (official speeches).
- **Q2 (ICCs & Domestic Welfare):** **No causal evidence found for ICCs** (`CAUSAL = 0`), though **strong causal evidence (`CAUSAL`) exists for domestic court speed and efficiency** increasing secured credit, firm size, investment, entrepreneurship, and productivity (Ponticelli & Alencar 2016; Visaria 2009; Giacomelli & Menon 2017; Kondylis & Stein 2023; Rao et al. 2026; Lichand & Soares 2014; Aberra & Chemin 2021; Chemin 2009, 2012, 2020; Boehm & Oberfield 2020).
- **Q3 (Global Welfare — Net New FDI vs. Diversion):** **No causal evidence found.** No study measures whether ICCs create net new global FDI or divert existing flows; the closest proxy (Corcoran & Gillanders 2015, `CORRELATIONAL`) finds no spatial FDI diversion from neighbors' Ease of Doing Business rankings.
- **Q4 (Closest Available Evidence):** International commercial arbitration / New York Convention access shows positive intensive-margin FDI associations (`CAUSAL_WEAK`, Myburgh & Paniagua 2016), whereas a 74-study meta-analysis of international investment agreements finds an effect "so small as to be considered zero" (`CORRELATIONAL`, Brada et al. 2021), and property-rights institutions dominate contracting institutions for aggregate growth (`CAUSAL`, Acemoglu & Johnson 2005).

## Evidence Labels

- `CAUSAL`: Randomized experiment (RCT), difference-in-differences (DiD), instrumental variables (IV), regression discontinuity (RDD), synthetic control (SC), or event study.
- `CAUSAL_WEAK`: Identification attempt exists, but authors describe the result as indicative/suggestive or face identification limits.
- `CORRELATIONAL`: Statistical association without a causal design.
- `DESCRIPTIVE`: Caseload data, user surveys, institutional evaluations.
- `CLAIM`: Statements by officials or institutions without empirical measurement.

## Repository Structure

- `data/` — `studies.csv` (30 studies), `icc_courts.csv` (11 courts), `fdi_panel.csv` (World Bank WDI 2000–2025), `search_log.csv`, `data_dictionary.md`, `dataset-metadata.json`.
- `notebooks/` — `01_build_dataset.ipynb`, `02_fdi_descriptive.ipynb`.
- `src/` — `collect.py` (WDI API fetcher), `validate.py` (schema, DOI, URL, label, and 40-word quote validator).
- `reports/` — `evidence_review.md` (full narrative synthesis with clickable links).
- `docs/` — Static GitHub Pages site (plain HTML/CSS/JS, zero trackers).
- `.github/workflows/` — `validate.yml`, `pages.yml`.

## Usage & Validation

```bash
python3 src/validate.py --base-dir .
```

## Limitations

Paywalled journal articles were verified using official abstracts, open author-hosted PDFs, or working papers; items where full text could not be opened are marked `verified = partial` with explicit notes. Descriptive FDI charts in `docs/fdi.html` are **not** causal evidence.

## Citation

See `CITATION.cff`. Code is licensed under MIT; data under CC-BY-4.0.
