import pandas as pd

INPUT_FILE = "historical_data.csv"
OUTPUT_FILE = "cleaned_historical_data.csv"

df = pd.read_csv(INPUT_FILE)

df = df.rename(columns={
    "Date": "match_date",
    "HomeTeam": "home_team",
    "AwayTeam": "away_team",
    "FTHG": "home_goals",
    "FTAG": "away_goals",
    "FTR": "result",
    "B365H": "home_odds",
    "B365D": "draw_odds",
    "B365A": "away_odds",
})

df["match_date"] = pd.to_datetime(df["match_date"], dayfirst=True, errors="coerce")

df["result"] = df["result"].map({
    "H": "HomeWin",
    "D": "Draw",
    "A": "AwayWin",
})

df["season"] = df["match_date"].dt.year

df["home_implied_prob"] = 1 / df["home_odds"]
df["draw_implied_prob"] = 1 / df["draw_odds"]
df["away_implied_prob"] = 1 / df["away_odds"]

df = df.dropna(subset=[
    "match_date", "home_team", "away_team", "result",
    "home_odds", "draw_odds", "away_odds",
    "home_goals", "away_goals"
]).copy()

df = df.sort_values("match_date").reset_index(drop=True)

# -------------------------
# FORM FEATURES
# -------------------------

def get_points(row, team):
    if row["result"] == "Draw":
        return 1
    if team == row["home_team"]:
        return 3 if row["result"] == "HomeWin" else 0
    return 3 if row["result"] == "AwayWin" else 0

form_points = []
form_goals_for = []
form_goals_against = []

team_history = {}

for _, row in df.iterrows():
    home = row["home_team"]
    away = row["away_team"]

    home_hist = team_history.get(home, [])
    away_hist = team_history.get(away, [])

    home_last5 = home_hist[-5:]
    away_last5 = away_hist[-5:]

    def compute_form(history):
        if not history:
            return 0, 0, 0
        pts = sum(h["points"] for h in history)
        gf = sum(h["gf"] for h in history)
        ga = sum(h["ga"] for h in history)
        return pts, gf, ga

    home_pts, home_gf, home_ga = compute_form(home_last5)
    away_pts, away_gf, away_ga = compute_form(away_last5)

    form_points.append((home_pts, away_pts))
    form_goals_for.append((home_gf, away_gf))
    form_goals_against.append((home_ga, away_ga))

    home_record = {
        "points": get_points(row, home),
        "gf": row["home_goals"],
        "ga": row["away_goals"],
    }
    away_record = {
        "points": get_points(row, away),
        "gf": row["away_goals"],
        "ga": row["home_goals"],
    }

    team_history.setdefault(home, []).append(home_record)
    team_history.setdefault(away, []).append(away_record)

df["home_points_last5"] = [x[0] for x in form_points]
df["away_points_last5"] = [x[1] for x in form_points]
df["home_goals_for_last5"] = [x[0] for x in form_goals_for]
df["away_goals_for_last5"] = [x[1] for x in form_goals_for]
df["home_goals_against_last5"] = [x[0] for x in form_goals_against]
df["away_goals_against_last5"] = [x[1] for x in form_goals_against]

df["form_diff"] = df["home_points_last5"] - df["away_points_last5"]
df["goal_diff_last5"] = df["home_goals_for_last5"] - df["away_goals_for_last5"]
df["defense_diff_last5"] = df["away_goals_against_last5"] - df["home_goals_against_last5"]

# -------------------------
# ELO FEATURES
# -------------------------

INITIAL_ELO = 1500
K_FACTOR = 20
HOME_ADVANTAGE = 60

elo_ratings = {}
home_elos = []
away_elos = []
expected_home_probs = []

def expected_score(rating_a, rating_b):
    return 1 / (1 + 10 ** (-(rating_a - rating_b) / 400))

for _, row in df.iterrows():
    home = row["home_team"]
    away = row["away_team"]

    home_elo = elo_ratings.get(home, INITIAL_ELO)
    away_elo = elo_ratings.get(away, INITIAL_ELO)

    # store PRE-MATCH ratings as features
    home_elos.append(home_elo)
    away_elos.append(away_elo)

    exp_home = expected_score(home_elo + HOME_ADVANTAGE, away_elo)
    exp_away = 1 - exp_home
    expected_home_probs.append(exp_home)

    if row["result"] == "HomeWin":
        actual_home = 1.0
        actual_away = 0.0
    elif row["result"] == "Draw":
        actual_home = 0.5
        actual_away = 0.5
    else:
        actual_home = 0.0
        actual_away = 1.0

    new_home_elo = home_elo + K_FACTOR * (actual_home - exp_home)
    new_away_elo = away_elo + K_FACTOR * (actual_away - exp_away)

    elo_ratings[home] = new_home_elo
    elo_ratings[away] = new_away_elo

df["home_elo"] = home_elos
df["away_elo"] = away_elos
df["elo_diff"] = df["home_elo"] - df["away_elo"]
df["elo_expected_home"] = expected_home_probs
df["combined_strength"] = df["form_diff"] + (df["elo_diff"] / 100)

df.to_csv(OUTPUT_FILE, index=False)

print(f"Saved {OUTPUT_FILE} with {len(df)} rows")
print(df[[
    "match_date", "home_team", "away_team",
    "home_elo", "away_elo", "elo_diff",
    "home_points_last5", "away_points_last5","combined_strength"
]].head())