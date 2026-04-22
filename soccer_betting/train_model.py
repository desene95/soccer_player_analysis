import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, log_loss

INPUT_FILE = "cleaned_historical_data.csv"
MODEL_FILE = "model.joblib"

df = pd.read_csv(INPUT_FILE)
df["match_date"] = pd.to_datetime(df["match_date"], errors="coerce")

required_cols = [
    "season",
    "result",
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

feature_cols = [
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

df = df.dropna(subset=feature_cols + ["result", "season"]).copy()

TEST_SEASON = df["season"].max()

train_df = df[df["season"] < TEST_SEASON].copy()
valid_df = df[df["season"] == TEST_SEASON].copy()

if train_df.empty:
    raise ValueError("Training set is empty. Check your season column.")
if valid_df.empty:
    raise ValueError("Validation set is empty. Check your season column.")

print("Train seasons:", sorted(train_df["season"].unique()))
print("Test season:", TEST_SEASON)
print("Train rows:", len(train_df))
print("Validation rows:", len(valid_df))

X_train = train_df[feature_cols]
y_train = train_df["result"]

X_valid = valid_df[feature_cols]
y_valid = valid_df["result"]

base_model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    min_samples_leaf=5,
    max_depth=10,
    n_jobs=-1,
)

model = CalibratedClassifierCV(
    estimator=base_model,
    method="isotonic",
    cv=3,
)

model.fit(X_train, y_train)

preds = model.predict(X_valid)
probs = model.predict_proba(X_valid)

accuracy = accuracy_score(y_valid, preds)
ll = log_loss(y_valid, probs, labels=model.classes_)

print("Classes:", model.classes_)
print("Validation accuracy:", round(accuracy, 4))
print("Validation log loss:", round(ll, 4))

joblib.dump(
    {
        "model": model,
        "feature_cols": feature_cols,
        "test_season": TEST_SEASON,
    },
    MODEL_FILE,
)

print(f"Saved model package to {MODEL_FILE}")