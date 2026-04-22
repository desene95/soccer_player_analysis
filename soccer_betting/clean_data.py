import pandas as pd
import glob

# path to your files
files = glob.glob("seasons/EPL-*.csv")

df_list = []

for file in files:
    df = pd.read_csv(file)
    df["season_file"] = file  # optional (helps debugging)
    df_list.append(df)

# combine all into one dataframe
combined_df = pd.concat(df_list, ignore_index=True)

# sort by date (important later)
combined_df["Date"] = pd.to_datetime(combined_df["Date"], dayfirst=True, errors="coerce")
combined_df = combined_df.sort_values("Date")

# save final dataset
combined_df.to_csv("historical_data.csv", index=False)

print("Done. Rows:", len(combined_df))