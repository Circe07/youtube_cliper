output "s3_bucket_name" {
  value = aws_s3_bucket.assets.bucket
}

output "s3_bucket_arn" {
  value = aws_s3_bucket.assets.arn
}

output "jobs_queue_url" {
  value = aws_sqs_queue.jobs.id
}

output "jobs_queue_arn" {
  value = aws_sqs_queue.jobs.arn
}

output "jobs_queue_name" {
  value = aws_sqs_queue.jobs.name
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.address
}

output "app_secret_arn" {
  value = aws_secretsmanager_secret.app.arn
}
