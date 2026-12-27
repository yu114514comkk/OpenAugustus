param([string]$Jdk8 = '', [string]$PythonPath = '', [int]$Jobs = 2, [switch]$SkipCompile)
$ErrorActionPreference = 'Stop'
$python = & (Join-Path $PSScriptRoot 'tools\ResolvePython.ps1') -PythonPath $PythonPath
$buildArguments = @((Join-Path $PSScriptRoot 'build.py'), '--jobs', "$Jobs")
if ($Jdk8) { $buildArguments += @('--jdk8', $Jdk8) }
if ($SkipCompile) { $buildArguments += '--skip-compile' }
& $python @buildArguments
if ($LASTEXITCODE -ne 0) { throw 'OpenAugustus build failed. Inspect build/logs.' }
