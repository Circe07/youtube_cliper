variable "project_name" {
  type    = string
  default = "clipper-ai"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "vpc_id" {
  type = string
}

variable "private_subnet_ids" {
  type = list(string)
}

variable "public_subnet_ids" {
  type = list(string)
}

variable "domain_name" {
  type = string
}

variable "route53_zone_id" {
  type = string
}

variable "s3_bucket_name" {
  type = string
}

variable "db_name" {
  type    = string
  default = "clipper_ai"
}

variable "db_username" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}

variable "api_image_uri" {
  type = string
}

variable "worker_image_uri" {
  type = string
}

variable "api_port" {
  type    = number
  default = 8000
}

variable "api_cpu" {
  type    = number
  default = 512
}

variable "api_memory" {
  type    = number
  default = 1024
}

variable "worker_cpu" {
  type    = number
  default = 1024
}

variable "worker_memory" {
  type    = number
  default = 2048
}

variable "api_desired_count" {
  type    = number
  default = 1
}

variable "worker_desired_count" {
  type    = number
  default = 1
}

variable "worker_min_capacity" {
  type    = number
  default = 1
}

variable "worker_max_capacity" {
  type    = number
  default = 10
}

variable "worker_target_messages_per_task" {
  type    = number
  default = 5
}

variable "enable_github_oidc" {
  type    = bool
  default = true
}

variable "github_repository" {
  type = string
}

variable "github_branch" {
  type    = string
  default = "main"
}

variable "alarm_actions" {
  type    = list(string)
  default = []
}
