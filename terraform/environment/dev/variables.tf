variable "project_id" {
  type = string
  default = "ai-mumbo-jumbo"
}

variable "region" {
  type    = string
  default = "northamerica-northeast1"
}

variable "zone" {
  type    = string
  default = "northamerica-northeast1-a"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "bucket_name" {
  type = string
  default = "ai-mumbo-jumbo-bucket"
}

variable "artifact_registry_repo" {
  type    = string
  default = "football-ai"
}

variable "cloud_run_service_name" {
  type    = string
  default = "football-ai-api"
}

variable "workbench_name" {
  type    = string
  default = "football-ai-wb"
}

variable "cloud_run_image" {
  type = string
  default = "northamerica-northeast1-docker.pkg.dev/ai-mumbo-jumbo/football-ai/api:latest"
  # example:
  # northamerica-northeast1-docker.pkg.dev/my-project/football-ai/api:latest
}

variable "allow_unauthenticated" {
  type    = bool
  default = false
}

variable "workbench_machine_type" {
  type    = string
  default = "e2-standard-4"
}

variable "workbench_boot_disk_size_gb" {
  type    = number
  default = 150
}