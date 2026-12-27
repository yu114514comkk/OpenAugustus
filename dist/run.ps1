param([Parameter(ValueFromRemainingArguments=$true)][string[]]$GameArgs)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
$classpath = @(
  (Join-Path $here 'openaugustus-classes.jar'),
  (Join-Path $root 'libs\guava-33.1.0-jre.jar'),
  (Join-Path $root 'libs\augustus-runtime-deps.jar'),
  (Join-Path $root 'libs\commons-lang3-3.3.2.jar'),
  (Join-Path $root 'libs\jinput-2.0.5.jar'),
  (Join-Path $root 'libs\jsr305-3.0.2.jar'),
  (Join-Path $root 'libs\annotations-24.0.1.jar'),
  (Join-Path $root 'libs\javafx8\lib\ext\jfxrt.jar')
) -join ';'
# Use Zulu 8.0.51 by default: the 8.0.192 ca-fx JRE fails to load the Intel
# OpenGL ICD and silently falls back to GDI Generic 1.1 (no hardware GL).
$java = $null
if ($env:JAVA8_HOME -and (Test-Path (Join-Path $env:JAVA8_HOME 'bin\java.exe'))) { $java = Join-Path $env:JAVA8_HOME 'bin\java.exe' }
if (-not $java -and (Test-Path 'C:\Program Files\Zulu\zulu-8\bin\java.exe')) { $java = 'C:\Program Files\Zulu\zulu-8\bin\java.exe' }
if (-not $java) { $java = 'java' }
$natives = Join-Path $here 'natives'
$jvmArgs = @('-cp', $classpath, ("-Djava.library.path=$natives"), 'Start')
if ($GameArgs) { & $java @jvmArgs @GameArgs } else { & $java @jvmArgs }
