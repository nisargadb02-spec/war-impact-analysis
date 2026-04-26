import pandas as pd
import numpy as np
import country_converter as coco
import os
import logging

# 1. Silence the spammy country_converter warnings
logging.getLogger('country_converter').setLevel(logging.ERROR)

# Initialize converter
cc = coco.CountryConverter()

def clean_gdp(path):
    print(f"Reading GDP from {path}...")
    gdp = pd.read_csv(path)
    
    # In your file, 'economy' contains the ISO3 codes
    gdp = gdp.rename(columns={'economy': 'iso3'})
    
    # Identify year columns (e.g., YR2010, YR2011...)
    year_cols = [c for c in gdp.columns if "YR" in c]
    
    # Reshape from wide to long
    gdp = gdp.melt(id_vars=['iso3'], value_vars=year_cols, var_name='year', value_name='gdp')
    
    # Clean Year (remove 'YR') and convert to numbers
    gdp['year'] = gdp['year'].str.replace("YR", "").astype(int)
    gdp['gdp'] = pd.to_numeric(gdp['gdp'], errors='coerce')
    
    # Filter: Keep only actual countries (removes regions like 'AFE', 'WLD')
    # We use 'not_found=None' to easily drop non-country rows
    valid_iso3 = cc.convert(names=gdp['iso3'].unique().tolist(), to='ISO3', not_found=None)
    iso_map = dict(zip(gdp['iso3'].unique(), valid_iso3))
    gdp['iso3'] = gdp['iso3'].map(iso_map)
    
    return gdp.dropna(subset=['iso3'])

def clean_acled(path):
    print(f"Reading ACLED from {path}...")
    acled = pd.read_csv(path)
    acled.columns = acled.columns.str.lower().str.strip()
    
    # Convert country names to ISO3
    acled['iso3'] = cc.convert(names=acled['country'].tolist(), to='ISO3')
    
    # Aggregate by country and year
    acled_agg = acled.groupby(['iso3', 'year'], as_index=False).agg({
        'events': 'sum',
        'fatalities': 'sum'
    })
    return acled_agg

def clean_unhcr(path):
    print(f"Reading UNHCR from {path}...")
    unhcr = pd.read_csv(path)
    # Standardize column names (Year -> year, Country of Origin ISO -> country_of_origin_iso)
    unhcr.columns = unhcr.columns.str.strip().str.lower().str.replace(" ", "_")
    
    # Use Country of Origin ISO as the key
    unhcr = unhcr.rename(columns={'country_of_origin_iso': 'iso3'})
    
    # Sum key displacement metrics
    metrics = ['refugees', 'asylum-seekers', 'idps']
    for col in metrics:
        if col in unhcr.columns:
            unhcr[col] = pd.to_numeric(unhcr[col], errors='coerce').fillna(0)
    
    unhcr['total_displaced'] = unhcr[metrics].sum(axis=1)
    
    # Aggregate totals by country and year
    return unhcr.groupby(['iso3', 'year'], as_index=False)['total_displaced'].sum()

def merge_and_save(gdp, acled, unhcr, output_path):
    print("Merging datasets...")
    # 1. Merge GDP with ACLED
    df = pd.merge(gdp, acled, on=['iso3', 'year'], how='left')
    
    # 2. Merge with UNHCR
    df = pd.merge(df, unhcr, on=['iso3', 'year'], how='left')
    
    # 3. Fill missing values (0 for conflict/displacement if no record exists)
    df['events'] = df['events'].fillna(0)
    df['fatalities'] = df['fatalities'].fillna(0)
    df['total_displaced'] = df['total_displaced'].fillna(0)
    
    # 4. Add country names, explicitly label bad codes as "DROP_ME"
    df['country_name'] = cc.convert(names=df['iso3'].tolist(), to='name_short', not_found='DROP_ME')
    
    # 5. Filter out the World Bank regional codes
    df = df[df['country_name'] != 'DROP_ME']
    
    # Ensure directory exists and save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"✅ Success! Clean dataset saved with {len(df)} country rows to {output_path}")
    return df

if __name__ == "__main__":
    # Correct paths relative to your project root
    GDP_PATH = "data/raw/gdp.csv"
    ACLED_PATH = "data/raw/acled.csv"
    UNHCR_PATH = "data/raw/unhcr.csv"
    OUTPUT_PATH = "data/processed/final_dataset.csv"
    
    try:
        gdp_df = clean_gdp(GDP_PATH)
        acled_df = clean_acled(ACLED_PATH)
        unhcr_df = clean_unhcr(UNHCR_PATH)
        
        final_df = merge_and_save(gdp_df, acled_df, unhcr_df, OUTPUT_PATH)
        print(final_df.head())
        
    except FileNotFoundError as e:
        print(f"❌ Error: Could not find one of the files. Details: {e}")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")