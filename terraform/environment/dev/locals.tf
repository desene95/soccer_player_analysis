locals {
  common_labels = {
    app = "football-ai"
    env = var.environment
  }

  required_services = [
    "compute.googleapis.com",
    "notebooks.googleapis.com",
    "aiplatform.googleapis.com",
    "storage.googleapis.com",
    "run.googleapis.com",
    "artifactregistry.googleapis.com",
    "cloudbuild.googleapis.com",
    "iam.googleapis.com"
  ]
}