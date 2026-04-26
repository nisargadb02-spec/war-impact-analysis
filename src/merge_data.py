import pandas as pd
from cleaner import clean_gdp, clean_unhcr, clean_acled, merge_all


def build_master_dataset():
    print("Loading datasets...")

    gdp = clean_gdp("data/raw/gdp.csv")
    unhcr = clean_unhcr("data/raw/unhcr.csv")
    acled = clean_acled("data/raw/acled.csv")

    print("Merging datasets...")

    df = merge_all(gdp, unhcr, acled)

    # Save final dataset
    df.to_csv("data/processed/master_dataset.csv", index=False)

    print("✅ Master dataset created!")
    print("Saved at: data/processed/master_dataset.csv")


if __name__ == "__main__":
    build_master_dataset()