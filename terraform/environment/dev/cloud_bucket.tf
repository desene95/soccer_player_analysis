# ---------------------------------------------------------
# Cloud Storage bucket
# ---------------------------------------------------------
resource "google_storage_bucket" "video_bucket" {
  name                        = var.bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = true

  labels = local.common_labels

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      age = 180
    }
    action {
      type = "SetStorageClass"
      storage_class = "COLDLINE"
    }
  }

  depends_on = [
    google_project_service.services
  ]
}

# Optional starter folder markers
resource "google_storage_bucket_object" "raw_prefix" {
  name    = "raw/.keep"
  bucket  = google_storage_bucket.video_bucket.name
  content = "keep"
 
}

resource "google_storage_bucket_object" "processed_prefix" {
  name    = "processed/.keep"
  bucket  = google_storage_bucket.video_bucket.name
  content = "keep"
  
}

resource "google_storage_bucket_object" "reports_prefix" {
  name    = "reports/.keep"
  bucket  = google_storage_bucket.video_bucket.name
  content = "keep"
  
}