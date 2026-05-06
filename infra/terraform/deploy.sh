#!/usr/bin/env bash
set -euo pipefail

REGION="${REGION:-us-east-1}"
TAG="${TAG:-latest}"
SKIP_TERRAFORM_INIT="${SKIP_TERRAFORM_INIT:-false}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

require_cmd aws
require_cmd docker
require_cmd terraform

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "==> Terraform apply (bootstrap repos/resources)"
if [[ "${SKIP_TERRAFORM_INIT}" != "true" ]]; then
  terraform -chdir="${SCRIPT_DIR}" init
fi
terraform -chdir="${SCRIPT_DIR}" apply -auto-approve

API_REPO="$(terraform -chdir="${SCRIPT_DIR}" output -raw ecr_api_repository_url)"
WORKER_REPO="$(terraform -chdir="${SCRIPT_DIR}" output -raw ecr_worker_repository_url)"
ALB_DNS="$(terraform -chdir="${SCRIPT_DIR}" output -raw alb_dns_name)"
REGISTRY="${API_REPO%%/*}"

echo "==> Docker login to ECR: ${REGISTRY}"
aws ecr get-login-password --region "${REGION}" | docker login --username AWS --password-stdin "${REGISTRY}"

echo "==> Build and push API image"
docker build -f "${REPO_ROOT}/docker/Dockerfile.api" -t "${API_REPO}:${TAG}" "${REPO_ROOT}"
docker push "${API_REPO}:${TAG}"

echo "==> Build and push Worker image"
docker build -f "${REPO_ROOT}/docker/Dockerfile.worker" -t "${WORKER_REPO}:${TAG}" "${REPO_ROOT}"
docker push "${WORKER_REPO}:${TAG}"

echo "==> Apply Terraform again to roll ECS services"
terraform -chdir="${SCRIPT_DIR}" apply -auto-approve

HEALTH_URL="https://${ALB_DNS}/health"
echo "==> Smoke test: ${HEALTH_URL}"
HTTP_STATUS="$(curl -sS -o /tmp/clipper-health.out -w "%{http_code}" "${HEALTH_URL}" || true)"
if [[ "${HTTP_STATUS}" != "200" ]]; then
  echo "Smoke test failed with status ${HTTP_STATUS}" >&2
  cat /tmp/clipper-health.out >&2 || true
  exit 1
fi

echo "Smoke test status: ${HTTP_STATUS}"
cat /tmp/clipper-health.out
