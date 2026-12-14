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
    throw "Python 3.10+ is required. Install Python and enable the Python launcher, then run install.bat again."
}

New-Item -ItemType Directory -Force -Path $appRoot, $bin | Out-Null
Write-Host "[1/4] Creating private Python runtime..." -ForegroundColor Magenta
if (-not (Test-Path (Join-Path $runtime "Scripts\python.exe"))) {
    & $python @pythonPrefix -m venv $runtime
    if ($LASTEXITCODE -ne 0) { throw "Could not create the private Python environment." }
}
$runtimePython = Join-Path $runtime "Scripts\python.exe"

Write-Host "[2/4] Installing 321 Code and dependencies..." -ForegroundColor Magenta
& $runtimePython -m pip install --disable-pip-version-check --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Could not prepare pip in the private runtime." }
& $runtimePython -m pip install --disable-pip-version-check $projectRoot
if ($LASTEXITCODE -ne 0) { throw "Could not install 321 Code dependencies." }

Write-Host "[3/4] Creating CMD commands..." -ForegroundColor Magenta
$shim = '@echo off' + [Environment]::NewLine + '"' + $runtimePython + '" -m main %*' + [Environment]::NewLine
Set-Content -Path (Join-Path $bin "321.cmd") -Value $shim -Encoding ASCII
Set-Content -Path (Join-Path $bin "321CODE.cmd") -Value $shim -Encoding ASCII

Write-Host "[4/4] Adding command folder to user PATH..." -ForegroundColor Magenta
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$pathParts = @()
if ($userPath) { $pathParts = $userPath -split ";" | Where-Object { $_ } }
if ($pathParts -notcontains $bin) {
    [Environment]::SetEnvironmentVariable("Path", ((@($pathParts) + $bin) -join ";"), "User")
}

foreach ($folder in @($appRoot, $runtime, $bin)) {
    if (Test-Path $folder) {
        $item = Get-Item -LiteralPath $folder -Force
        $item.Attributes = $item.Attributes -bor [IO.FileAttributes]::Hidden
    }
}
Write-Host ""
Write-Host "321 Code is installed." -ForegroundColor Green
Write-Host "Commands: 321 CODE   or   321CODE" -ForegroundColor Cyan
Write-Host "Close and reopen CMD before using the command in another terminal."
