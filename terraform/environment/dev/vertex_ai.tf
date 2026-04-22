# ---------------------------------------------------------
# Vertex AI Workbench
# Uses google_workbench_instance (current resource)
# ---------------------------------------------------------
resource "google_workbench_instance" "workbench" {
  name     = var.workbench_name
  location = var.zone

  gce_setup {
    machine_type = var.workbench_machine_type

    service_accounts {
      email = google_service_account.workbench_sa.email
    }

    boot_disk {
      disk_size_gb = var.workbench_boot_disk_size_gb
      disk_type    = "PD_STANDARD"
    }

    # Idle shutdown metadata is supported for Workbench
    metadata = {
      idle-timeout-seconds = "1800"
    }

    disable_public_ip = false
    tags              = ["vertex-ai-workbench"]
  }

  labels = local.common_labels

  depends_on = [
    google_project_service.services
  ]
}
