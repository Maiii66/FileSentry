# Builds lambda.zip for FileSentry (Lambda handler + validator package).
# Run from the repo root in PowerShell:
#   .\build_lambda.ps1

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$buildDir = Join-Path $root "build\lambda"
$zipPath = Join-Path $root "lambda.zip"

if (Test-Path $buildDir) {
    Remove-Item -Recurse -Force $buildDir
}
if (Test-Path $zipPath) {
    Remove-Item -Force $zipPath
}

New-Item -ItemType Directory -Path $buildDir | Out-Null

# Copy Lambda handler
Copy-Item -Path (Join-Path $root "aws\lambda_function.py") -Destination $buildDir

# Copy validator package
Copy-Item -Path (Join-Path $root "validator") -Destination (Join-Path $buildDir "validator") -Recurse

# Remove __pycache__ if any
Get-ChildItem -Path $buildDir -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force

Compress-Archive -Path (Join-Path $buildDir "*") -DestinationPath $zipPath -Force

Write-Host "Created $zipPath"
