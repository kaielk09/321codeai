$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$appRoot = Join-Path $env:LOCALAPPDATA "321Code"
$runtime = Join-Path $appRoot "runtime"
$bin = Join-Path $appRoot "bin"
$python = $null
$pythonPrefix = @()
if (Get-Command py -ErrorAction SilentlyContinue) {
    $python = (Get-Command py).Source
    $pythonPrefix = @("-3")
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $python = (Get-Command python).Source
} else {
    throw "Python 3.10+ jest wymagany. Zainstaluj Python i uruchom ponownie install.bat."
}
New-Item -ItemType Directory -Force -Path $appRoot, $bin | Out-Null
Write-Host ""
Write-Host "🚀 321 CODE • INSTALATOR WINDOWS" -ForegroundColor Cyan
Write-Host "[1/4] Przygotowuję prywatne środowisko Python..." -ForegroundColor Cyan
if (-not (Test-Path (Join-Path $runtime "Scripts\python.exe"))) {
    & $python @pythonPrefix -m venv $runtime
    if ($LASTEXITCODE -ne 0) { throw "Nie udało się utworzyć środowiska Python." }
}
$runtimePython = Join-Path $runtime "Scripts\python.exe"
Write-Host "[2/4] Instaluję 321 Code i zależności..." -ForegroundColor Yellow
& $runtimePython -m pip install --disable-pip-version-check --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Nie udało się przygotować pip." }
& $runtimePython -m pip install --disable-pip-version-check $projectRoot
if ($LASTEXITCODE -ne 0) { throw "Nie udało się zainstalować 321 Code." }\nWrite-Host "[2b/4] Instaluję klienta MCP dla Roblox Studio..." -ForegroundColor Magenta\n& $runtimePython -m pip install --disable-pip-version-check "mcp>=1.2,<2"\nif ($LASTEXITCODE -ne 0) { throw "Nie udało się zainstalować klienta MCP. Sprawdź połączenie i uruchom install.bat ponownie." }
Write-Host "[3/4] Tworzę komendy CMD..." -ForegroundColor Green
$q = [char]34
$nl = [Environment]::NewLine
$shim = "@echo off" + $nl +
        "chcp 65001 >nul" + $nl +
        "title 321 Code AI - Workspace" + $nl +
        "set PYTHONUTF8=1" + $nl +
        "if /I " + $q + "%~1" + $q + "=="+ $q + "UNINSTALL" + $q + " goto uninstall" + $nl +
        "if /I " + $q + "%~1" + $q + "=="+ $q + "CODE" + $q + " shift" + $nl +
        $q + $runtimePython + $q + " -m main %*" + $nl +
        "exit /b %errorlevel%" + $nl +
        ":uninstall" + $nl +
        "powershell -NoProfile -ExecutionPolicy Bypass -File " + $q + "%~dp0uninstall.ps1" + $q + $nl +
        "exit /b %errorlevel%" + $nl
Set-Content -Path (Join-Path $bin "321.cmd") -Value $shim -Encoding ASCII
Set-Content -Path (Join-Path $bin "321CODE.cmd") -Value $shim -Encoding ASCII
Copy-Item -LiteralPath (Join-Path $projectRoot "uninstall.ps1") -Destination (Join-Path $bin "uninstall.ps1") -Force
Write-Host "[4/4] Dodaję komendę 321 do PATH użytkownika..." -ForegroundColor Magenta
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$pathParts = @()
if ($userPath) { $pathParts = $userPath -split ";" | Where-Object { $_ } }
if ($pathParts -notcontains $bin) {
    [Environment]::SetEnvironmentVariable("Path", ((@($pathParts) + $bin) -join ";"), "User")
}
Write-Host ""
Write-Host "✅ Instalacja zakończona!" -ForegroundColor Green
Write-Host "▶ Uruchom: 321 code" -ForegroundColor Cyan
Write-Host "🗑️ Odinstaluj: 321 uninstall" -ForegroundColor Yellow
Write-Host "Zamknij i ponownie otwórz CMD, aby PATH został odświeżony."
