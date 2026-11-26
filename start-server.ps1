$ErrorActionPreference = 'Stop'
$venvPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$knownPython = Join-Path $env:LOCALAPPDATA 'Python/pythoncore-3.15-64/python.exe'
if (Test-Path -LiteralPath $venvPython) {
    $python = $venvPython
} elseif (Test-Path -LiteralPath $knownPython) {
    $python = $knownPython
} else {
    $python = (Get-Command python -ErrorAction Stop).Source
}
& $python (Join-Path $PSScriptRoot 'server.py')
exit $LASTEXITCODE
