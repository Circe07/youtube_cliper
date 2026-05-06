param(
    [string]$Region = "us-east-1",
    [string]$Tag = "latest",
    [switch]$SkipTerraformInit
)

$ErrorActionPreference = "Stop"

function Require-Command {
    param([string]$Name)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Missing required command: $Name"
    }
}

Require-Command "aws"
Require-Command "docker"
Require-Command "terraform"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Resolve-Path (Join-Path $scriptDir "..\..")

Write-Host "==> Terraform apply (bootstrap repos/resources)"
if (-not $SkipTerraformInit) {
    terraform -chdir=$scriptDir init
}
terraform -chdir=$scriptDir apply -auto-approve

$apiRepo = terraform -chdir=$scriptDir output -raw ecr_api_repository_url
$workerRepo = terraform -chdir=$scriptDir output -raw ecr_worker_repository_url
$albDns = terraform -chdir=$scriptDir output -raw alb_dns_name

$registry = ($apiRepo -split "/")[0]

Write-Host "==> Docker login to ECR: $registry"
aws ecr get-login-password --region $Region | docker login --username AWS --password-stdin $registry

Write-Host "==> Build and push API image"
docker build -f (Join-Path $repoRoot "docker\Dockerfile.api") -t "$apiRepo`:$Tag" $repoRoot
docker push "$apiRepo`:$Tag"

Write-Host "==> Build and push Worker image"
docker build -f (Join-Path $repoRoot "docker\Dockerfile.worker") -t "$workerRepo`:$Tag" $repoRoot
docker push "$workerRepo`:$Tag"

Write-Host "==> Apply Terraform again to roll ECS services"
terraform -chdir=$scriptDir apply -auto-approve

$healthUrl = "https://$albDns/health"
Write-Host "==> Smoke test: $healthUrl"
try {
    $response = Invoke-WebRequest -Uri $healthUrl -Method GET -UseBasicParsing -TimeoutSec 30
    Write-Host "Smoke test status: $($response.StatusCode)"
    Write-Host "Smoke test body: $($response.Content)"
}
catch {
    Write-Warning "Smoke test failed: $($_.Exception.Message)"
    Write-Warning "Verify ECS service health and ALB target registration."
    exit 1
}
