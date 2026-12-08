param([string] $Python = "python")

$ErrorActionPreference = "Stop"
$skillRoot = Split-Path -Parent $PSScriptRoot
$version = & $Python -c "import sys; print(f'{sys.version_info.major}{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$requirements = Join-Path $skillRoot "requirements.txt"
$runtime = Join-Path $skillRoot "runtime/python-$version"
& $Python -m pip install --target $runtime -r $requirements
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $Python (Join-Path $PSScriptRoot "shared_runtime.py")
exit $LASTEXITCODE
