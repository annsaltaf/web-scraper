$ErrorActionPreference = 'Stop'

param(
  [string]$Tag = "job-scraper:latest",
  [int]$Port = 8000
)

Write-Host "Running $Tag on http://127.0.0.1:$Port ... (Ctrl+C to stop)"
docker run --rm -p $Port:8000 --name job-scraper $Tag

