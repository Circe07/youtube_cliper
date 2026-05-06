terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "network" {
  source             = "./modules/network"
  project_name       = var.project_name
  vpc_id             = var.vpc_id
  public_subnet_ids  = var.public_subnet_ids
  api_port           = var.api_port
  domain_name        = var.domain_name
  route53_zone_id    = var.route53_zone_id
  alarm_actions      = var.alarm_actions
}

module "data" {
  source             = "./modules/data"
  project_name       = var.project_name
  s3_bucket_name     = var.s3_bucket_name
  private_subnet_ids = var.private_subnet_ids
  db_instance_class  = var.db_instance_class
  db_name            = var.db_name
  db_username        = var.db_username
  db_password        = var.db_password
  rds_security_group_id = module.network.rds_security_group_id
}

module "compute" {
  source                           = "./modules/compute"
  project_name                     = var.project_name
  aws_region                       = var.aws_region
  api_port                         = var.api_port
  api_cpu                          = var.api_cpu
  api_memory                       = var.api_memory
  worker_cpu                       = var.worker_cpu
  worker_memory                    = var.worker_memory
  api_desired_count                = var.api_desired_count
  worker_desired_count             = var.worker_desired_count
  worker_min_capacity              = var.worker_min_capacity
  worker_max_capacity              = var.worker_max_capacity
  worker_target_messages_per_task  = var.worker_target_messages_per_task
  private_subnet_ids               = var.private_subnet_ids
  api_image_uri                    = var.api_image_uri
  worker_image_uri                 = var.worker_image_uri
  api_security_group_id            = module.network.api_security_group_id
  api_target_group_arn             = module.network.api_target_group_arn
  data_s3_bucket_name              = module.data.s3_bucket_name
  data_s3_bucket_arn               = module.data.s3_bucket_arn
  jobs_queue_url                   = module.data.jobs_queue_url
  jobs_queue_arn                   = module.data.jobs_queue_arn
  jobs_queue_name                  = module.data.jobs_queue_name
  app_secret_arn                   = module.data.app_secret_arn
  enable_github_oidc               = var.enable_github_oidc
  github_repository                = var.github_repository
  github_branch                    = var.github_branch
  alarm_actions                    = var.alarm_actions
}
