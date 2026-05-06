# Terraform AWS bootstrap

Infra scaffold for deploying the API + worker stack on AWS.

## Module layout

- `modules/network`: ALB, ACM HTTPS cert + DNS validation, WAF, security groups
- `modules/data`: S3, SQS + DLQ, RDS, Secrets Manager
- `modules/compute`: ECR, ECS API/worker, IAM, CloudWatch logs, worker autoscaling

## Creates

- S3 bucket for source videos and rendered clips
- SQS queue for processing jobs
- SQS DLQ + redrive policy
- ECR repositories for API and worker images
- ECS cluster (Fargate) with two services: `api` and `worker`
- Public ALB forwarding to API service (`/health` healthcheck)
- ECS worker autoscaling policy based on SQS queue backlog
- RDS PostgreSQL instance
- Secrets Manager secret used by ECS tasks (`DATABASE_URL`)
- CloudWatch log groups
- IAM roles/policies for ECS task execution and app access

## Prerequisites

- Terraform >= 1.5
- AWS credentials configured locally (`aws configure` or env vars)
- Existing VPC and private subnets
- Public subnets for ALB
- Route53 hosted zone for your API domain

## Configure

1. Copy example vars:
   - `cp terraform.tfvars.example terraform.tfvars`
2. Edit values in `terraform.tfvars`:
   - VPC/public+private subnets
   - domain name + Route53 hosted zone id
   - bucket name
   - DB credentials
   - image URIs

## Deploy infra

```bash
terraform init
terraform plan
terraform apply
```

## One-command deploy scripts

- PowerShell (Windows): `./deploy.ps1`
- Bash (Linux/macOS): `./deploy.sh`

Both scripts do:
1. `terraform apply` (bootstrap resources and fetch outputs),
2. Docker build/push for API and worker images to ECR,
3. `terraform apply` again to roll ECS services,
4. smoke test `https://<alb_dns_name>/health`.

Optional params:
- PowerShell: `./deploy.ps1 -Region us-east-1 -Tag latest`
- Bash: `REGION=us-east-1 TAG=latest ./deploy.sh`

## GitHub Actions CD

Workflow file: `.github/workflows/deploy-aws.yml`

Trigger:
- push to `main`
- manual `workflow_dispatch`

Required GitHub repository secrets:
- `AWS_ROLE_TO_ASSUME` (recommended: use `github_actions_role_arn` Terraform output)
- `AWS_REGION`
- `TF_VAR_PROJECT_NAME`
- `TF_VAR_VPC_ID`
- `TF_VAR_PUBLIC_SUBNET_IDS` (JSON list, example: `["subnet-a","subnet-b"]`)
- `TF_VAR_PRIVATE_SUBNET_IDS` (JSON list)
- `TF_VAR_DOMAIN_NAME`
- `TF_VAR_ROUTE53_ZONE_ID`
- `TF_VAR_S3_BUCKET_NAME`
- `TF_VAR_DB_NAME`
- `TF_VAR_DB_USERNAME`
- `TF_VAR_DB_PASSWORD`
- `TF_VAR_DB_INSTANCE_CLASS`
- `TF_VAR_API_PORT`
- `TF_VAR_API_CPU`
- `TF_VAR_API_MEMORY`
- `TF_VAR_WORKER_CPU`
- `TF_VAR_WORKER_MEMORY`
- `TF_VAR_API_DESIRED_COUNT`
- `TF_VAR_WORKER_DESIRED_COUNT`
- `TF_VAR_WORKER_MIN_CAPACITY`
- `TF_VAR_WORKER_MAX_CAPACITY`
- `TF_VAR_WORKER_TARGET_MESSAGES_PER_TASK`

OIDC notes:
- Terraform now provisions an optional GitHub OIDC IAM role (`enable_github_oidc = true`).
- Set `github_repository` and `github_branch` in tfvars.
- After first apply, copy output `github_actions_role_arn` into GitHub secret `AWS_ROLE_TO_ASSUME`.
- Then remove any legacy static AWS key secrets from the repository.

The workflow runs tests, applies Terraform, builds/pushes API+worker images with the commit SHA tag, reapplies Terraform, and smoke-tests `https://<alb_dns_name>/health`.

## Observability alarms

CloudWatch alarms are now provisioned for:
- ALB 5xx spike (`HTTPCode_ELB_5XX_Count`)
- ECS API CPU high (`CPUUtilization`)
- SQS backlog high (`ApproximateNumberOfMessagesVisible`)

Use `alarm_actions` to attach SNS topics or other alarm targets.

## Build and push Docker images

Use outputs `ecr_api_repository_url` and `ecr_worker_repository_url` after apply.

```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com

docker build -f ../../docker/Dockerfile.api -t clipper-ai-api:latest ../..
docker tag clipper-ai-api:latest <api-ecr-url>:latest
docker push <api-ecr-url>:latest

docker build -f ../../docker/Dockerfile.worker -t clipper-ai-worker:latest ../..
docker tag clipper-ai-worker:latest <worker-ecr-url>:latest
docker push <worker-ecr-url>:latest
```

Then run:

```bash
terraform apply
```

to roll services with the current task definitions.

## Notes

- API URL is available in Terraform output `alb_dns_name`.
- HTTP traffic is redirected to HTTPS automatically.
- Secrets Manager now injects `DATABASE_URL` into containers.
- For stronger security, keep `terraform.tfvars` out of VCS and move DB password input to CI secrets or `TF_VAR_db_password`.
