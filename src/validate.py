"""Validation script for icc-fdi-evidence dataset and repository."""
import argparse
import json
import os
import re
import sys
import pandas as pd

VALID_EVIDENCE_LABELS = {"CAUSAL", "CAUSAL_WEAK", "CORRELATIONAL", "DESCRIPTIVE", "CLAIM"}
VALID_ACCESS = {"open", "abstract_only", "paywalled"}
VALID_OUTCOMES = {"FDI", "credit", "firm_size", "GDP", "trade", "other"}
VALID_METHODS = {
    "RCT", "DiD", "IV", "RDD", "SC", "event_study", "OLS", "panel", "meta", "descriptive"
}
VALID_DIRECTIONS = {"positive", "negative", "null", "mixed"}
VALID_RELEVANCE = {"direct", "proxy", "background"}
VALID_VERIFIED = {"yes", "partial", "no"}

REQUIRED_STUDY_COLS = [
    "study_id", "authors", "year", "title", "venue", "doi", "url_read",
    "version_read", "access", "court_or_institution", "country", "period",
    "unit_of_analysis", "outcome", "method", "evidence_label",
    "effect_size_text", "effect_direction", "sample_size",
    "key_quote_original", "key_quote_location", "relevance_to_icc",
    "verified", "verification_note", "date_accessed",
]


def validate_studies(path: str, check_urls: bool = False) -> list[str]:
    errors = []
    df = pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")
    missing_cols = [c for c in REQUIRED_STUDY_COLS if c not in df.columns]
    if missing_cols:
        errors.append(f"studies.csv missing columns: {missing_cols}")
        return errors

    if df["study_id"].duplicated().any():
        errors.append("studies.csv has duplicate study_id values")

    doi_re = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")
    url_re = re.compile(r"^https?://")

    for idx, row in df.iterrows():
        sid = row["study_id"] or f"row_{idx}"
        if row["evidence_label"] not in VALID_EVIDENCE_LABELS:
            errors.append(f"{sid}: invalid evidence_label '{row['evidence_label']}'")
        if row["access"] not in VALID_ACCESS:
            errors.append(f"{sid}: invalid access '{row['access']}'")
        if row["outcome"] not in VALID_OUTCOMES:
            errors.append(f"{sid}: invalid outcome '{row['outcome']}'")
        if row["method"] not in VALID_METHODS:
            errors.append(f"{sid}: invalid method '{row['method']}'")
        if row["effect_direction"] not in VALID_DIRECTIONS:
            errors.append(f"{sid}: invalid effect_direction '{row['effect_direction']}'")
        if row["relevance_to_icc"] not in VALID_RELEVANCE:
            errors.append(f"{sid}: invalid relevance_to_icc '{row['relevance_to_icc']}'")
        if row["verified"] not in VALID_VERIFIED:
            errors.append(f"{sid}: invalid verified '{row['verified']}'")

        doi = row["doi"].strip()
        if doi and doi.lower() not in {"none", "n/a", "unverified"}:
            if not doi_re.match(doi):
                errors.append(f"{sid}: malformed DOI '{doi}'")

        url = row["url_read"].strip()
        if not url_re.match(url):
            errors.append(f"{sid}: invalid url_read '{url}'")

        quote = row["key_quote_original"].strip()
        if quote and quote.lower() != "unverified":
            words = quote.split()
            if len(words) > 40:
                errors.append(f"{sid}: key_quote_original exceeds 40 words ({len(words)})")

    if check_urls:
        import requests
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (compatible; Google-Agent; "
                "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
            )
        }
        for _, row in df.iterrows():
            url = row["url_read"].strip()
            try:
                r = requests.head(url, headers=headers, allow_redirects=True, timeout=10)
                if r.status_code >= 400:
                    r = requests.get(url, headers=headers, timeout=10, stream=True)
                    if r.status_code >= 400:
                        errors.append(f"{row['study_id']}: URL returned HTTP {r.status_code} ({url})")
            except Exception as exc:
                errors.append(f"{row['study_id']}: URL check failed ({url}): {exc}")

    return errors


def validate_courts(path: str) -> list[str]:
    errors = []
    df = pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")
    req = [
        "court", "country", "year_established", "legal_basis",
        "official_site_url", "caseload_by_year", "foreign_party_share",
        "appeal_route", "enforcement_instruments",
    ]
    missing = [c for c in req if c not in df.columns]
    if missing:
        errors.append(f"icc_courts.csv missing columns: {missing}")
    if len(df) < 11:
        errors.append(f"icc_courts.csv has only {len(df)} courts; expected >= 11")
    return errors


def validate_fdi(path: str) -> list[str]:
    errors = []
    df = pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")
    req = ["country_iso3", "year", "fdi_inflow_usd", "fdi_stock_usd", "gdp_usd", "source", "source_version", "date_downloaded"]
    missing = [c for c in req if c not in df.columns]
    if missing:
        errors.append(f"fdi_panel.csv missing columns: {missing}")
    if len(df) == 0:
        errors.append("fdi_panel.csv is empty")
    return errors


def validate_metadata(path: str) -> list[str]:
    errors = []
    with open(path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    for k in ["title", "id", "licenses", "keywords", "description"]:
        if k not in meta or not meta[k]:
            errors.append(f"dataset-metadata.json missing '{k}'")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", default=".")
    parser.add_argument("--check-urls", action="store_true")
    args = parser.parse_args()

    data_dir = os.path.join(args.base_dir, "data")
    all_errors = []
    all_errors.extend(validate_studies(os.path.join(data_dir, "studies.csv"), check_urls=args.check_urls))
    all_errors.extend(validate_courts(os.path.join(data_dir, "icc_courts.csv")))
    all_errors.extend(validate_fdi(os.path.join(data_dir, "fdi_panel.csv")))
    all_errors.extend(validate_metadata(os.path.join(data_dir, "dataset-metadata.json")))

    if all_errors:
        print("VALIDATION FAILED:")
        for e in all_errors:
            print(" -", e)
        sys.exit(1)
    print("ALL VALIDATIONS PASSED.")


if __name__ == "__main__":
    main()
