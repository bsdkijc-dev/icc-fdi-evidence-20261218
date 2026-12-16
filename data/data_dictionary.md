# Data Dictionary — `international-commercial-courts-fdi-evidence`

## 1. `studies.csv`
One row per empirical, descriptive, or institutional study screened.

- `study_id`: Unique identifier (`S01`–`S30`).
- `authors`, `year`, `title`, `venue`, `doi`: Bibliographic metadata. `doi` is `none` if no DOI exists (e.g., working papers/reports).
- `url_read`: Exact URL consulted or verified.
- `version_read`: Version consulted (open PDF, official abstract page, working paper, or search snippet).
- `access`: `open` | `abstract_only` | `paywalled`.
- `court_or_institution`: Specific ICC, domestic court reform, or international institution studied.
- `country`: Country or `Cross-country`.
- `period`: Sample period studied.
- `unit_of_analysis`: Unit of observation (e.g., firm, loan, municipality, country-pair).
- `outcome`: `FDI` | `credit` | `firm_size` | `GDP` | `trade` | `other`.
- `method`: `RCT` | `DiD` | `IV` | `RDD` | `SC` | `event_study` | `OLS` | `panel` | `meta` | `descriptive`.
- `evidence_label`:
  - `CAUSAL`: Randomized experiment, DiD, IV, RDD, synthetic control, or event study.
  - `CAUSAL_WEAK`: Identification attempt exists, but authors describe result as indicative/suggestive or face identification limits.
  - `CORRELATIONAL`: Statistical association without a causal design.
  - `DESCRIPTIVE`: Caseload data, surveys, institutional evaluations.
  - `CLAIM`: Statements by officials or institutions without measurement.
- `effect_size_text`, `effect_direction` (`positive` | `negative` | `null` | `mixed`), `sample_size`.
- `key_quote_original`: Verbatim quote (<= 40 words) from the source, or `unverified` if paywalled/unavailable.
- `key_quote_location`: Page, section, or abstract location.
- `relevance_to_icc`: `direct` (studies an ICC) | `proxy` (arbitration, IIAs, domestic court efficiency) | `background`.
- `verified`: `yes` (opened and verified) | `partial` (bibliographic/snippet verified, full text paywalled or restricted) | `no`.
- `verification_note`, `date_accessed`.

## 2. `icc_courts.csv`
Institutional profiles and sourced caseload data for 10 modern ICCs (including BIBC, which was not established) plus the London Commercial Court comparator.

## 3. `fdi_panel.csv`
Macroeconomic and FDI panel (2000–2025) from the World Bank World Development Indicators (WDI) API:
- `country_iso3`, `country_name`, `year`
- `fdi_inflow_usd`: `BX.KLT.DINV.CD.WD` (FDI net inflows, BoP, current US$).
- `fdi_stock_usd`: Left blank (`""`) because WDI does not carry UNCTAD inward FDI stock directly.
- `gdp_usd`: `NY.GDP.MKTP.CD` (GDP, current US$).
- `fdi_inflow_pct_gdp`: `BX.KLT.DINV.WD.GD.ZS` (FDI net inflows, % of GDP).
- `source`, `source_version`, `date_downloaded`.

## 4. `search_log.csv`
Log of search queries, databases, dates, and screening counts.
