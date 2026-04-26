import country_converter as coco
import pandas as pd

cc = coco.CountryConverter()

# World Bank / UN region codes to REMOVE
INVALID_ISO3 = {
    "WLD", "SSA", "SSF", "SAS", "EAS", "LCN", "MEA",
    "HIC", "LIC", "LMC", "UMC", "TEC", "TLA", "TEA",
    "TSA", "TMN", "PRE", "PST", "OSS"
}

# Full list of real ISO3 countries from library
VALID_ISO3 = set(cc.data["ISO3"].dropna().unique())


def filter_real_countries(df, col="iso3"):
    """
    Keep only real countries (remove regions, aggregates, fake ISO codes)
    """

    print("Before cleaning countries:", df[col].nunique())

    df = df.copy()

    # remove nulls
    df = df[df[col].notna()]

    # force uppercase
    df[col] = df[col].astype(str).str.upper()

    # remove known invalid region codes
    df = df[~df[col].isin(INVALID_ISO3)]

    # keep only valid ISO3 countries
    df = df[df[col].isin(VALID_ISO3)]

    # enforce ISO3 format
    df = df[df[col].str.len() == 3]

    print("After cleaning countries:", df[col].nunique())

    return df