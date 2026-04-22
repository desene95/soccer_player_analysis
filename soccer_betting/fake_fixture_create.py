import pandas as pd

df = pd.read_csv("cleaned_historical_data.csv")
df["match_date"] = pd.to_datetime(df["match_date"])

fixtures = df.tail(10)[[
    "match_date", "home_team", "away_team",
    "home_odds", "draw_odds", "away_odds",
    "home_implied_prob", "draw_implied_prob", "away_implied_prob"
]].copy()

fixtures.to_csv("cleaned_upcoming_fixtures.csv", index=False)
print("Saved cleaned_upcoming_fixtures.csv")