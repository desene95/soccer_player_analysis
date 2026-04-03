# ---------------------------------------------------------
# Service accounts
# ---------------------------------------------------------
resource "google_service_account" "workbench_sa" {
  account_id   = "football-ai-workbench-sa"
  display_name = "Football AI Workbench Service Account"
}

resource "google_service_account" "cloud_run_sa" {
  account_id   = "football-ai-cloudrun-sa"
  display_name = "Football AI Cloud Run Service Account"
}

# Optional: give Workbench access to the bucket
resource "google_project_iam_member" "workbench_storage_admin" {
  project = var.project_id
  role    = "roles/storage.admin"
  member  = "serviceAccount:${google_service_account.workbench_sa.email}"
}

# Optional: give Cloud Run read/write access to bucket
resource "google_project_iam_member" "cloudrun_storage_admin" {
  project = var.project_id
  role    = "roles/storage.admin"
  member  = "serviceAccount:${google_service_account.cloud_run_sa.email}"
}

# Optional: allow Cloud Run service account to invoke Vertex AI APIs later
resource "google_project_iam_member" "cloudrun_vertex_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.cloud_run_sa.email}"
}