$ErrorActionPreference = 'Stop'

param(
  [string]$Tag = "job-scraper:latest"
)

Write-Host "Building Docker image $Tag ..."
docker build -t $Tag .
Write-Host "Done."

