import joblib
import pandas as pd

MODEL_FILE = "model.joblib"
INPUT_FILE = "cleaned_historical_data.csv"
OUTPUT_FILE = "backtest_value_bets.csv"

EDGE_THRESHOLD = 0.03
STAKE = 1.0

df = pd.read_csv(INPUT_FILE)
df["match_date"] = pd.to_datetime(df["match_date"], errors="coerce")

required_cols = [
    "season",
    "result",
    "home_team",
    "away_team",
    "home_odds",
    "draw_odds",
    "away_odds",
    "home_points_last5",
    "away_points_last5",
    "form_diff",
    "goal_diff_last5",
    "defense_diff_last5",
    "elo_diff",
    "elo_expected_home",
    "combined_strength",
]

missing = [c for c in required_cols if c not in df.columns]
if missing:
    raise ValueError(f"Missing required columns: {missing}")

model_package = joblib.load(MODEL_FILE)
model = model_package["model"]
feature_cols = model_package["feature_cols"]
test_season = model_package["test_season"]

df = df.dropna(subset=feature_cols + [
    "season", "result", "home_team", "away_team",
    "home_odds", "draw_odds", "away_odds"
]).copy()

test_df = df[df["season"] == test_season].copy().reset_index(drop=True)

if test_df.empty:
    raise ValueError(f"Test set is empty for season {test_season}.")

print("Backtest season:", test_season)
print("Backtest rows:", len(test_df))

# Market implied probabilities for edge comparison only
test_df["home_implied_prob"] = 1 / test_df["home_odds"]
test_df["draw_implied_prob"] = 1 / test_df["draw_odds"]
test_df["away_implied_prob"] = 1 / test_df["away_odds"]

probs = model.predict_proba(test_df[feature_cols])
classes = list(model.classes_)

for i, cls in enumerate(classes):
    test_df[f"prob_{cls}"] = probs[:, i]

# Ensure columns always exist
for cls in ["HomeWin", "Draw", "AwayWin"]:
    col = f"prob_{cls}"
    if col not in test_df.columns:
        test_df[col] = 0.0

test_df["edge_HomeWin"] = test_df["prob_HomeWin"] - test_df["home_implied_prob"]
test_df["edge_Draw"] = test_df["prob_Draw"] - test_df["draw_implied_prob"]
test_df["edge_AwayWin"] = test_df["prob_AwayWin"] - test_df["away_implied_prob"]

edge_cols = ["edge_HomeWin", "edge_Draw", "edge_AwayWin"]

pick_map = {
    "edge_HomeWin": "HomeWin",
    "edge_Draw": "Draw",
    "edge_AwayWin": "AwayWin",
}

odds_map = {
    "HomeWin": "home_odds",
    "Draw": "draw_odds",
    "AwayWin": "away_odds",
}

test_df["best_edge_col"] = test_df[edge_cols].idxmax(axis=1)
test_df["best_edge"] = test_df[edge_cols].max(axis=1)
test_df["best_pick"] = test_df["best_edge_col"].map(pick_map)
test_df["bet_flag"] = test_df["best_edge"] > EDGE_THRESHOLD

test_df["chosen_odds"] = test_df.apply(
    lambda row: row[odds_map[row["best_pick"]]],
    axis=1,
)

test_df["bet_won"] = (
    (test_df["best_pick"] == test_df["result"]) &
    (test_df["bet_flag"])
)

test_df["profit"] = 0.0
test_df.loc[test_df["bet_flag"] & test_df["bet_won"], "profit"] = (
    test_df["chosen_odds"] - STAKE
)
test_df.loc[test_df["bet_flag"] & ~test_df["bet_won"], "profit"] = -STAKE

bets_df = test_df[test_df["bet_flag"]].copy()
bets_df = bets_df.sort_values("best_edge", ascending=False)

bets_df.to_csv(OUTPUT_FILE, index=False)

num_bets = len(bets_df)
wins = int(bets_df["bet_won"].sum()) if num_bets else 0
win_rate = bets_df["bet_won"].mean() if num_bets else 0.0
total_profit = bets_df["profit"].sum() if num_bets else 0.0
roi = total_profit / num_bets if num_bets else 0.0

print(f"Saved {OUTPUT_FILE}")
print(f"Number of bets: {num_bets}")
print(f"Wins: {wins}")
print(f"Win rate: {win_rate:.4f}")
print(f"Total profit: {total_profit:.4f}")
print(f"ROI per bet: {roi:.4f}")

if num_bets > 0:
    print("\nProfit by pick:")
    print(bets_df.groupby("best_pick")["profit"].sum())

    print("\nBest edge distribution:")
    print(bets_df["best_edge"].describe())

    print("\nSample bets:")
    print(
        bets_df[
            [
                "match_date",
                "home_team",
                "away_team",
                "result",
                "best_pick",
                "best_edge",
                "chosen_odds",
                "bet_won",
                "profit",
            ]
        ].head(20)
    )
else:
    print("No bets passed the edge threshold.")