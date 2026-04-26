import pandas as pd
import numpy as np

def load_data(path):
    print("Loading dataset...")
    return pd.read_csv(path)


def create_features(df):
    print("Creating features...")

    # Avoid division by zero
    df['gdp'] = df['gdp'].replace(0, np.nan)

    # 1. Conflict intensity
    df['conflict_intensity'] = df['fatalities'] / (df['events'] + 1)

    # 2. Displacement per event
    df['displacement_per_event'] = df['total_displaced'] / (df['events'] + 1)

    # 3. GDP per conflict event
    df['gdp_per_event'] = df['gdp'] / (df['events'] + 1)

    # 4. Log GDP (better for modeling)
    df['log_gdp'] = np.log1p(df['gdp'])

    # 5. Conflict flag
    df['has_conflict'] = (df['events'] > 0).astype(int)

    # Fill NaNs safely
    df = df.fillna(0)

    return df


def save_features(df, path):
    df.to_csv(path, index=False)
    print(f"✅ Features saved to {path}")


if __name__ == "__main__":
    INPUT = "data/processed/final_dataset.csv"
    OUTPUT = "data/processed/features.csv"

    df = load_data(INPUT)
    df = create_features(df)
    save_features(df, OUTPUT)

    print(df.head())