# ---------------------------------------------------------
# Artifact Registry repo for Cloud Run images
# ---------------------------------------------------------
resource "google_artifact_registry_repository" "docker_repo" {
  location      = var.region
  repository_id = var.artifact_registry_repo
  description   = "Docker repository for football AI services"
  format        = "DOCKER"

  labels = local.common_labels

  depends_on = [
    google_project_service.services
  ]
}