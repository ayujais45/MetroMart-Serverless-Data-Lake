
output "s3_bucket_name" {
  description = "MetroMart data lake S3 bucket"
  value       = aws_s3_bucket.data_lake.bucket
}

output "glue_catalog_database" {
  description = "MetroMart Glue Catalog database"
  value       = aws_glue_catalog_database.data_catalog.name
}

output "cloudwatch_log_group" {
  description = "MetroMart pipeline log group"
  value       = aws_cloudwatch_log_group.pipeline_logs.name
}

output "glue_execution_role" {
  description = "IAM role used by AWS Glue"
  value       = aws_iam_role.glue_role.name
}
