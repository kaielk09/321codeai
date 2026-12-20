$ErrorActionPreference = "Stop"

$appRoot = Join-Path $env:LOCALAPPDATA "321Code"
$bin = Join-Path $appRoot "bin"
$exe = Join-Path $bin "321-code-ui.exe"
$assetUrl = "https://github.com/kaielk09/321codeai/releases/download/windows-latest/321-code-ui-windows-x64.zip"
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("321code-" + [guid]::NewGuid().ToString("N"))

Write-Host ""
Write-Host "321 CODE AI - INSTALATOR C++ WINDOWS" -ForegroundColor Magenta
try {
    New-Item -ItemType Directory -Force -Path $tempRoot, $bin | Out-Null
    $archive = Join-Path $tempRoot "321-code-ui.zip"
    Write-Host "[1/3] Pobieram gotową aplikację C++ z GitHub Releases..." -ForegroundColor Cyan
    Invoke-WebRequest -Uri $assetUrl -OutFile $archive
    if (!(Test-Path $archive) -or (Get-Item $archive).Length -lt 1024) {
        throw "Pobrane archiwum jest puste lub niekompletne."
    }

    Write-Host "[2/3] Sprawdzam i instaluję plik EXE..." -ForegroundColor Yellow
    $unpack = Join-Path $tempRoot "unpacked"
    Expand-Archive -LiteralPath $archive -DestinationPath $unpack -Force
    $downloadedExe = Join-Path $unpack "321-code-ui.exe"
    if (!(Test-Path $downloadedExe)) { throw "W archiwum brakuje 321-code-ui.exe." }
    Copy-Item -LiteralPath $downloadedExe -Destination $exe -Force

    Write-Host "[3/3] Tworzę polecenie CMD..." -ForegroundColor Green
    $shim = @'
@echo off
setlocal
if /I "%~1"=="uninstall" goto uninstall
if /I "%~1"=="code" shift
"%~dp0321-code-ui.exe" %*
exit /b %errorlevel%
:uninstall
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0uninstall.ps1"
exit /b %errorlevel%
'@
    Set-Content -LiteralPath (Join-Path $bin "321.cmd") -Value $shim -Encoding ASCII
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "uninstall.ps1") -Destination (Join-Path $bin "uninstall.ps1") -Force

    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $parts = @()
    if ($userPath) { $parts = $userPath -split ";" | Where-Object { $_ } }
    if ($parts -notcontains $bin) {
        [Environment]::SetEnvironmentVariable("Path", ((@($parts) + $bin) -join ";"), "User")
    }
    Write-Host ""
    Write-Host "Instalacja zakończona." -ForegroundColor Green
    Write-Host "Zamknij i otwórz CMD, a następnie wpisz: 321 code" -ForegroundColor Cyan
}
finally {
    if (Test-Path $tempRoot) { Remove-Item -LiteralPath $tempRoot -Recurse -Force }
}
