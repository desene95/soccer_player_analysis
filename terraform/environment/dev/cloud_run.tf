# ---------------------------------------------------------
# Cloud Run service
# ---------------------------------------------------------
resource "google_cloud_run_v2_service" "api" {
  name     = var.cloud_run_service_name
  location = var.region

  deletion_protection = false

  template {
    service_account = google_service_account.cloud_run_sa.email
    timeout         = "300s"

    scaling {
      min_instance_count = 0
      max_instance_count = 2
    }

    containers {
      image = var.cloud_run_image

      ports {
        container_port = 8080
      }

      env {
        name  = "PROJECT_ID"
        value = var.project_id
      }

      env {
        name  = "BUCKET_NAME"
        value = google_storage_bucket.video_bucket.name
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "1Gi"
        }
      }
    }
  }

  labels = local.common_labels

  depends_on = [
    google_project_service.services,
    google_artifact_registry_repository.docker_repo
  ]
}

# ---------------------------------------------------------
# Optional public access for Cloud Run
# ---------------------------------------------------------
resource "google_cloud_run_v2_service_iam_member" "public_invoker" {
  count    = var.allow_unauthenticated ? 1 : 0
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}