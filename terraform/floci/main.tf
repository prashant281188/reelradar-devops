resource "aws_s3_bucket" "reelradar_assests" {
  bucket        = "reelradar-terraform-assests-local"
  force_destroy = false

  tags = {
    Project     = "ReelRadar"
    Environment = "local"
    ManagedBy   = "Terraform"
    Purpose     = "Day-11-IaC-Practice"
  }
}