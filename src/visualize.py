import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/processed/features.csv")

# Top conflict countries
top_conflict = df.groupby('country_name')['events'].sum().sort_values(ascending=False).head(10)

plt.figure()
top_conflict.plot(kind='bar')
plt.title("Top 10 Conflict Countries")
plt.ylabel("Total Events")
plt.tight_layout()
plt.savefig("outputs/top_conflict.png")

# GDP vs Conflict
plt.figure()
plt.scatter(df['log_gdp'], df['events'])
plt.xlabel("Log GDP")
plt.ylabel("Events")
plt.title("GDP vs Conflict")
plt.tight_layout()
plt.savefig("outputs/gdp_vs_conflict.png")

print("✅ Charts saved in outputs/")