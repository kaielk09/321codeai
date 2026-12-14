$ErrorActionPreference = "Stop"
$appRoot = Join-Path $env:LOCALAPPDATA "321Code"
$bin = Join-Path $appRoot "bin"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath) {
    $newPath = (($userPath -split ";" | Where-Object { $_ -and $_.TrimEnd([char]92) -ne $bin.TrimEnd([char]92) }) -join ";")
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
}
if (Test-Path $appRoot) { Remove-Item -LiteralPath $appRoot -Recurse -Force }
Write-Host "321 Code runtime removed. Project files and model files outside AppData were not touched." -ForegroundColor Green
