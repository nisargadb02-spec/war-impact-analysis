import wbgapi as wb
import pandas as pd

def download_gdp():
    print("Downloading GDP data...")

    gdp = wb.data.DataFrame(
        'NY.GDP.MKTP.CD',
        time=range(2010, 2024)
    )

    gdp.to_csv("data/raw/gdp.csv")
    print("GDP saved successfully!")

if __name__ == "__main__":
    download_gdp()