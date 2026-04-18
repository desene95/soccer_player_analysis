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