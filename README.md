# soccer_player_analysis

# Login
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID

# Create WIF Pool
 gcloud iam workload-identity-pools create "github-pool" --project="ai-mumbo-jumbo" --location="global" --display-name="Github Pool"

 # Create provider
 gcloud iam workload-identity-pools providers create-oidc "github-provider" \
  --project="ai-mumbo-jumbo" \
  --location="global" \
  --workload-identity-pool="github-pool" \
  --display-name="GitHub Provider" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.repository_owner=assertion.repository_owner" \
  --attribute-condition="assertion.repository_owner=='desene95'" 

# Creare SA
gcloud iam service-accounts create github-actions-sa \
  --display-name="GitHub-Actions-SA"

# IAM Binding
gcloud projects add-iam-policy-binding ai-mumbo-jumbo --member="serviceAccount:github-actions-sa@ai-mumbo-jumbo.iam.gserviceaccount.com" --role="roles/editor"

# Allow impersonation
gcloud iam service-accounts add-iam-policy-binding github-actions-sa@ai-mumbo-jumbo.iam.gserviceaccount.com --project="ai-mumbo-jumbo" --role="roles/iam.workloadIdentityUser" --member="principalSet://iam.googleapis.com/projects/432601842453/locations/global/workloadIdentityPools/github-pool/attribute.repository/desene95/soccer_player_analysis"

# provider resource name
projects/432601842453/locations/global/workloadIdentityPools/github-pool/providers/github-provider

# needed roles
gcloud projects add-iam-policy-binding ai-mumbo-jumbo \
  --member="serviceAccount:github-actions-sa@ai-mumbo-jumbo.iam.gserviceaccount.com" \
  --role="roles/resourcemanager.projectIamAdmin"

gcloud projects add-iam-policy-binding ai-mumbo-jumbo \
  --member="serviceAccount:github-actions-sa@ai-mumbo-jumbo.iam.gserviceaccount.com" \
  --role="roles/serviceusage.serviceUsageAdmin"

gcloud iam service-accounts add-iam-policy-binding \
  football-ai-cloudrun-sa@ai-mumbo-jumbo.iam.gserviceaccount.com \
  --member="serviceAccount:github-actions-sa@ai-mumbo-jumbo.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountUser"

# Working with vertex AI
- Upload clip to gs://ai-mumbo-jumbo-bucket/raw/clips/
- Go to Vertex AI
  Go to Workbench
  Find your instance, likely football-ai-wb
  If it is stopped, start it
  Click Open JupyterLab
- Inside JupyterLab:
  create a new Python notebook
  use a Python 3 kernel
- install the basic packages
  !pip install ultralytics opencv-python google-cloud-storage
- copy the clip from GCS into Workbench
  !mkdir -p /home/jupyter/data
  !gcloud storage cp gs://ai-mumbo-jumbo-bucket/raw/clips/clip1.mp4 /home/jupyter/data/clip1.mp4


# Soccer Betting
- Geneate historical data csv using clean_data.py file

🧠 PROJECT SUMMARY (What you built)

You now have a full pipeline:

Raw data → Feature engineering → Model → Backtest → Evaluation

Specifically:

✅ Multi-season dataset (EPL CSVs combined)
✅ Cleaned dataset with consistent schema
✅ Feature engineering (form + ELO)
✅ Model training (RandomForest)
✅ Probability calibration
✅ Backtesting engine
✅ Season-based stress testing

👉 This is a real ML system, not a toy.

🔧 CHECKLIST — WHAT WE TRIED
1. Data Setup
 Combined multiple CSV files into one dataset
 Cleaned and standardized columns
 Created target (HomeWin / Draw / AwayWin)
 Sorted data chronologically
 Added season column for proper splits
2. Baseline Model (Odds only)
 Features: odds + implied probabilities
 Result: ~break-even

👉 Insight:

Odds alone ≈ bookmaker → no edge
3. Backtesting System
 Built betting simulation (stake, profit, ROI)
 Added edge-based betting logic
 Validated model using historical matches

👉 Key concept learned:

Accuracy ≠ Profitability
4. Feature Engineering — FORM
 Last 5 matches:
points
goals scored
goals conceded
 Derived features:
form_diff
goal_diff_last5

👉 Result:

ROI turned positive (~+2–3%)

👉 Insight:

Form adds real signal beyond odds
5. Feature Engineering — ELO
 Implemented rolling ELO ratings
 Added:
elo_diff
elo_expected_home

👉 Initial result:

Performance got worse ❌

👉 Fix:

 Removed raw home_elo, away_elo
 Kept relative features only
 Added combined_strength

👉 Result:

ROI improved again (~+3.5%) ✅

👉 Insight:

ELO works only when used as relative signal
6. Edge Threshold Tuning
 Tested 0.03
 Tested 0.05

👉 Result:

Higher threshold → WORSE performance ❌

👉 Insight:

Model confidence ≠ real edge
7. Season-Based Stress Test (CRITICAL)
 Train on older seasons
 Test on latest season only

👉 Result:

ROI collapsed (-16% to -42%) ❌

👉 Insight:

Model does NOT generalize yet
8. Probability Calibration
 Added CalibratedClassifierCV

👉 Result:

Still negative ❌

👉 Insight:

Problem is not just calibration — model signal is weak
9. Bet Breakdown Analysis

You discovered:

HomeWin → BIG losses ❌
Draw → consistently negative ❌
AwayWin → closest to neutral / slightly positive ⚠️

👉 Insight:

Model performs differently per outcome
🚨 KEY LESSONS (MOST IMPORTANT PART)
1. Bookmakers are VERY strong
You are not “predicting better”
You are trying to find small mistakes
2. Features matter more than models
Form helped
Bad ELO usage hurt
Calibration alone didn’t fix anything
3. Confidence is dangerous
Higher predicted edge ≠ better bets
4. Backtesting must be realistic
Random split = misleading
Season split = truth
5. Specialization is likely required
One model for all outcomes → weak
Narrow strategy → potential edge
📊 CURRENT STATE

Your model is:

✅ Technically correct
❌ Not profitable out-of-sample
⚠️ Shows weak signal in AwayWin only
🚀 NEXT SESSION CHECKLIST

Start here next time:

Strategy refinement
 Remove HomeWin bets
 Remove Draw bets
 Test AwayWin-only strategy
Threshold experiments
 Test 0.02 / 0.03 / 0.04
 Compare ROI vs number of bets
Model simplification
 Try form-only model again (no ELO)
 Compare vs current model
Feature improvements (next level)
 Add longer-term form (last 10 matches)
 Add goal difference trends
 Add home vs away specific form
Validation
 Test across multiple seasons (not just latest)
🧠 FINAL TAKEAWAY

You didn’t fail — you did something most people never do:

You proved your model does NOT generalize

That’s the step right before building one that does.