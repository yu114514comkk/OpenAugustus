param([string]$PythonPath = '')
$ErrorActionPreference = 'Stop'
if ($PythonPath) { if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) { throw "Python executable not found: $PythonPath" }; return $PythonPath }
$bundled = Join-Path (Split-Path $PSScriptRoot -Parent) 'build-tools\python\python.exe'
if (Test-Path -LiteralPath $bundled -PathType Leaf) { return $bundled }
foreach ($name in @('python','python3')) {
    $tool = Get-Command $name -ErrorAction SilentlyContinue
    if ($tool -and $tool.Source -notmatch '\\Microsoft\\WindowsApps\\') { return $tool.Source }
}
# The WindowsApps python.exe is a Store alias stub that the check above skips,
# so probe the per-user pythoncore installation directly as a fallback.
foreach ($pattern in @(
    (Join-Path $env:LOCALAPPDATA 'Python\pythoncore-*\python.exe'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python3*\python.exe'),
    (Join-Path $env:ProgramFiles 'Python3*\python.exe')
)) {
    $found = Get-ChildItem -Path $pattern -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.FullName }
}
throw 'Python 3 is required. Pass -PythonPath or restore build-tools/python.'
