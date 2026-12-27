output "s3_bucket_name" {
  description = "Name of the Terraform-managed ReelRadar S3 bucket"
  value       = aws_s3_bucket.reelradar_assests.id
}

output "s3_bucket_arn" {
  value       = aws_s3_bucket.reelradar_assests.arn
  description = "ARN of the Terraform-managed ReelRadar S3 bucket"
}