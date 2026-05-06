output "ecr_api_repository_url" {
  value = module.compute.ecr_api_repository_url
}

output "ecr_worker_repository_url" {
  value = module.compute.ecr_worker_repository_url
}

output "s3_bucket_name" {
  value = module.data.s3_bucket_name
}

output "sqs_queue_url" {
  value = module.data.jobs_queue_url
}

output "rds_endpoint" {
  value = module.data.rds_endpoint
}

output "ecs_cluster_name" {
  value = module.compute.ecs_cluster_name
}

output "alb_dns_name" {
  value = module.network.alb_dns_name
}

output "secrets_manager_secret_arn" {
  value = module.data.app_secret_arn
}

output "waf_web_acl_arn" {
  value = module.network.waf_arn
}

output "github_actions_role_arn" {
  value = module.compute.github_actions_role_arn
}
