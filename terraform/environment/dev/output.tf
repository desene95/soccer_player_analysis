output "bucket_name" {
  value = google_storage_bucket.video_bucket.name
}

output "artifact_registry_repo" {
  value = google_artifact_registry_repository.docker_repo.id
}

output "workbench_name" {
  value = google_workbench_instance.workbench.name
}

output "cloud_run_service_name" {
  value = google_cloud_run_v2_service.api.name
}

output "cloud_run_uri" {
  value = google_cloud_run_v2_service.api.uri
}