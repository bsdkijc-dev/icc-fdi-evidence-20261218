"""Reproducible World Bank WDI FDI & GDP data collector for icc-fdi-evidence."""
from datetime import date
import time
import pandas as pd
import requests

COUNTRIES = [
    "SGP", "ARE", "QAT", "KAZ", "NLD", "CHN", "GBR", "FRA", "DEU", "BEL",
    "IDN", "MYS", "THA", "KOR", "JPN", "USA", "IND", "BRA", "WLD",
]
INDICATORS = {
    "fdi_inflow_usd": "BX.KLT.DINV.CD.WD",
    "gdp_usd": "NY.GDP.MKTP.CD",
    "fdi_inflow_pct_gdp": "BX.KLT.DINV.WD.GD.ZS",
}
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; Google-Agent; "
        "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
    )
}


def fetch_wdi_panel(output_path: str = "data/fdi_panel.csv") -> pd.DataFrame:
    rows = {}
    last_updated = None
    for col, ind in INDICATORS.items():
        for i in range(0, len(COUNTRIES), 5):
            batch = ";".join(COUNTRIES[i : i + 5])
            url = (
                f"https://api.worldbank.org/v2/country/{batch}/indicator/{ind}"
                "?format=json&date=2000:2025&per_page=1000"
            )
            for _ in range(3):
                try:
                    resp = requests.get(url, headers=HEADERS, timeout=45)
                    if resp.status_code == 200:
                        js = resp.json()
                        if len(js) > 1 and js[1]:
                            last_updated = js[0].get("lastupdated", last_updated)
                            for rec in js[1]:
                                iso3 = rec.get("countryiso3code")
                                yr = int(rec.get("date"))
                                key = (iso3, yr)
                                if key not in rows:
                                    rows[key] = {
                                        "country_iso3": iso3,
                                        "country_name": rec["country"]["value"],
                                        "year": yr,
                                    }
                                rows[key][col] = rec.get("value")
                        break
                except Exception:
                    time.sleep(2)

    df = pd.DataFrame(list(rows.values())).sort_values(["country_iso3", "year"])
    df["fdi_stock_usd"] = ""
    df["source"] = "World Bank World Development Indicators (WDI API)"
    df["source_version"] = f"lastupdated:{last_updated}"
    df["date_downloaded"] = str(date.today())
    cols = [
        "country_iso3",
        "country_name",
        "year",
        "fdi_inflow_usd",
        "fdi_stock_usd",
        "gdp_usd",
        "fdi_inflow_pct_gdp",
        "source",
        "source_version",
        "date_downloaded",
    ]
    df = df[cols]
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    out = fetch_wdi_panel()
    print(f"Wrote {len(out)} rows to data/fdi_panel.csv")
