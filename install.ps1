$ErrorActionPreference = "Stop"
$appRoot = Join-Path $env:LOCALAPPDATA "321Code"
$appDir = Join-Path $appRoot "app"
$venv = Join-Path $appDir ".venv"
$bin = Join-Path $appRoot "bin"
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("321code-" + [guid]::NewGuid().ToString("N"))
$sourceUrl = "https://codeload.github.com/kaielk09/321codeai/tar.gz/refs/heads/main"

Write-Host ""
Write-Host "321 CODE AI - INSTALATOR PEŁNEJ APLIKACJI" -ForegroundColor Magenta
try {
    if (!(Get-Command py -ErrorAction SilentlyContinue)) { throw "Nie znaleziono Python Launcher (py). Zainstaluj Python 3.10 lub nowszy." }
    $pythonVersion = & py -3 -c "import sys; print('%d.%d' % sys.version_info[:2])"
    if ($LASTEXITCODE -ne 0) { throw "Nie znaleziono działającego Pythona 3.10+." }
    $versionParts = $pythonVersion.Trim().Split(".")
    if ([int]$versionParts[0] -lt 3 -or ([int]$versionParts[0] -eq 3 -and [int]$versionParts[1] -lt 10)) { throw "Wymagany Python 3.10+. Wykryto: $pythonVersion" }

    New-Item -ItemType Directory -Force -Path $tempRoot, $appRoot, $bin | Out-Null
    $archive = Join-Path $tempRoot "source.tar.gz"
    Write-Host "[1/4] Pobieram pełny projekt z GitHub..." -ForegroundColor Cyan
    Invoke-WebRequest -Uri $sourceUrl -OutFile $archive
    if (!(Test-Path $archive) -or (Get-Item $archive).Length -lt 10000) { throw "Pobrane źródła są niekompletne." }

    Write-Host "[2/4] Rozpakowuję aplikację..." -ForegroundColor Yellow
    $extract = Join-Path $tempRoot "source"
    New-Item -ItemType Directory -Force -Path $extract | Out-Null
    tar.exe -xzf $archive -C $extract
    $sourceDir = Get-ChildItem -LiteralPath $extract -Directory | Select-Object -First 1
    if (!$sourceDir -or !(Test-Path (Join-Path $sourceDir.FullName "main.py"))) { throw "W archiwum nie znaleziono main.py." }
    if (Test-Path $appDir) { Remove-Item -LiteralPath $appDir -Recurse -Force }
    Move-Item -LiteralPath $sourceDir.FullName -Destination $appDir

    Write-Host "[3/4] Tworzę środowisko i instaluję zależności..." -ForegroundColor Yellow
    & py -3 -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw "Nie udało się utworzyć środowiska Python." }
    $venvPython = Join-Path $venv "Scripts\python.exe"
    & $venvPython -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "Nie udało się zaktualizować pip." }
    & $venvPython -m pip install -e $appDir
    if ($LASTEXITCODE -ne 0) { throw "Instalacja zależności nie powiodła się." }

    Write-Host "[4/4] Tworzę polecenie CMD..." -ForegroundColor Green
    $shim = @'
@echo off
setlocal
if /I "%~1"=="uninstall" goto uninstall
if /I "%~1"=="code" shift
"%~dp0321-code.cmd" %*
exit /b %errorlevel%
:uninstall
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0uninstall.ps1"
exit /b %errorlevel%
'@
    Set-Content -LiteralPath (Join-Path $bin "321.cmd") -Value $shim -Encoding ASCII
    $runner = @'
@echo off
setlocal
"%~dp0..\app\.venv\Scripts\python.exe" "%~dp0..\app\main.py" CODE %*
exit /b %errorlevel%
'@
    Set-Content -LiteralPath (Join-Path $bin "321-code.cmd") -Value $runner -Encoding ASCII
    Copy-Item -LiteralPath (Join-Path $appDir "uninstall.ps1") -Destination (Join-Path $bin "uninstall.ps1") -Force

    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $parts = @()
    if ($userPath) { $parts = $userPath -split ";" | Where-Object { $_ } }
    if ($parts -notcontains $bin) { [Environment]::SetEnvironmentVariable("Path", ((@($parts) + $bin) -join ";"), "User") }
    Write-Host "Zainstalowano pełną aplikację Textual: konfigurator + workspace." -ForegroundColor Green
    Write-Host "Otwórz nowe CMD i wpisz: 321 code" -ForegroundColor Cyan
}
finally {
    if (Test-Path $tempRoot) { Remove-Item -LiteralPath $tempRoot -Recurse -Force }
}