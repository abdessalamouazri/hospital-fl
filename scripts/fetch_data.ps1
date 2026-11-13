# Download the four processed UCI Heart Disease hospital files into data/raw.
$base = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease"
$dest = Join-Path $PSScriptRoot "..\data\raw"
New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($h in "cleveland", "hungarian", "switzerland", "va") {
    Invoke-WebRequest "$base/processed.$h.data" -OutFile (Join-Path $dest "$h.data")
    Write-Host "fetched $h"
}
