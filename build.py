"""OpenAugustus build script.

Standalone build for the reconstructed OpenAugustus source tree (JDK 8).

Compiles every source file in ``src/main/java`` against the jars in ``libs/``,
bundles the compiled classes together with ``src/main/resources`` into a single
runnable jar (``dist/openaugustus-classes.jar``), extracts the LWJGL/OpenAL/
JInput natives into ``dist/natives`` and writes a ``dist/build-report.json``.

Usage:
    python build.py [--jdk8 PATH] [--jobs N] [--skip-compile]
"""

from pathlib import Path
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

root = Path(__file__).resolve().parent

# Dependencies that must be on the compile/runtime classpath. The order matters:
# the complete guava jar must shadow the trimmed guava classes bundled inside
# augustus-runtime-deps.jar.
LIBS = [
    "guava-33.1.0-jre.jar",
    "augustus-runtime-deps.jar",
    "commons-lang3-3.3.2.jar",
    "jinput-2.0.5.jar",
    "jsr305-3.0.2.jar",
    "annotations-24.0.1.jar",
    "lombok-1.18.30.jar",
]
JAVAFX_JAR = "javafx8/lib/ext/jfxrt.jar"

MAIN_CLASS = "Start"
NATIVE_EXTENSIONS = (".dll", ".so", ".dylib")

parser = argparse.ArgumentParser(description="Build the reconstructed OpenAugustus client")
parser.add_argument("--jdk8", type=Path, default=Path(os.environ["JAVA8_HOME"]) if os.environ.get("JAVA8_HOME") else None,
                    help="JDK 8 home (must include JDK, not just the JRE)")
parser.add_argument("--jobs", type=int, default=2, help="Parallel javac chunks")
parser.add_argument("--skip-compile", action="store_true", help="Reuse build/classes from a previous run")
args = parser.parse_args()


def find_jdk():
    """Locate a JDK 8 home with javac.exe / javac."""
    candidates = []
    if args.jdk8:
        candidates.append(args.jdk8)
    for env in ("JAVA8_HOME", "JAVA_HOME"):
        if os.environ.get(env):
            candidates.append(Path(os.environ[env]))
    # Common Zulu 8 installs on this machine. Prefer “zulu-8” (8.0.51): the
    # 8.0.192 “ca-fx” JRE fails to load the Intel OpenGL ICD on some systems
    # (falls back to GDI Generic 1.1), so the 8.0.51 runtime is the known-good
    # one for hardware-accelerated OpenGL here.
    zulu = Path(r"C:\Program Files\Zulu")
    if zulu.exists():
        candidates += sorted(zulu.glob("zulu-8*"))
        candidates += sorted(zulu.glob("zulu8*"))
    for cand in candidates:
        javac = cand / "bin" / "javac.exe"
        if not javac.is_file():
            javac = cand / "bin" / "javac"
        if javac.is_file():
            return cand
    # Fall back to javac on PATH.
    found = shutil.which("javac")
    if found:
        return Path(found).resolve().parent.parent
    raise SystemExit("JDK 8 not found. Pass --jdk8 <path to JDK 8 home> or set JAVA8_HOME.")


jdk = find_jdk()
javac = jdk / "bin" / "javac.exe"
java = jdk / "bin" / "java.exe"
if not javac.is_file():
    javac = jdk / "bin" / "javac"
if not java.is_file():
    java = jdk / "bin" / "java"

dist = root / "dist"
build = root / "build"
classes = build / "classes"
dist.mkdir(exist_ok=True)
classes.mkdir(parents=True, exist_ok=True)

classpath = ";".join(str(root / "libs" / lib) for lib in LIBS) + ";" + str(root / "libs" / JAVAFX_JAR)
if os.name != "nt":
    classpath = classpath.replace(";", ":")

for lib in LIBS:
    if not (root / "libs" / lib).is_file():
        raise SystemExit("Missing dependency jar: libs/" + lib)
if not (root / "libs" / JAVAFX_JAR).is_file():
    raise SystemExit("Missing JavaFX runtime: libs/" + JAVAFX_JAR)


def run(label, *command, cwd=None):
    """Run a subprocess, log to build/logs/<label>.log, fail on non-zero exit."""
    command = [str(c) for c in command]
    logs = build / "logs"
    logs.mkdir(exist_ok=True)
    with (logs / (label + ".log")).open("w", encoding="utf-8") as log:
        done = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, cwd=str(cwd) if cwd else None)
    if done.returncode:
        tail = (logs / (label + ".log")).read_text(encoding="utf-8", errors="replace")[-18000:]
        print(tail, flush=True)
        raise RuntimeError(label + " failed; see " + str(logs))


# ---------------------------------------------------------------- compile
sources = sorted((root / "src" / "main" / "java").rglob("*.java"))
if not sources:
    raise SystemExit("No source files found under src/main/java")

if not args.skip_compile:
    # Clean previous output so stale classes never leak into the package.
    for old in classes.glob("*"):
        if old.is_dir():
            shutil.rmtree(old)
        else:
            old.unlink()

    # Compile every source file in a single javac invocation. Splitting the
    # tree across separate invocations does not work because the Minecraft,
    # Augustus and ViaVersion packages reference each other.
    argfile = build / "sources.txt"
    # javac decodes @argfiles with the platform ANSI code page, so keep the
    # paths relative to the project root (the subprocess cwd) to avoid
    # non-ASCII directory names breaking the file lookup.
    argfile.write_text("\n".join(p.relative_to(root).as_posix() for p in sources), encoding="ascii")
    rel_cp = ";".join(["libs/" + lib for lib in LIBS] + ["libs/" + JAVAFX_JAR])
    print("Compiling", len(sources), "sources with", jdk, flush=True)
    run(
        "compile",
        javac,
        "-J-Duser.language=en",
        "-J-Duser.country=US",
        "-J-Xmx2g",
        "-encoding", "UTF-8",
        "-source", "1.8",
        "-target", "1.8",
        "-nowarn",
        "-Xmaxerrs", "5000",
        "-cp", rel_cp,
        "-d", "build/classes",
        "@build/sources.txt",
        cwd=root,
    )
    print("Compiled OK", flush=True)

class_count = sum(1 for _ in classes.rglob("*.class"))
if class_count == 0:
    raise SystemExit("No classes were produced - compile failed")


# ---------------------------------------------------------------- package
manifest_lines = [
    "Manifest-Version: 1.0",
    "Main-Class: " + MAIN_CLASS,
    "Created-By: OpenAugustus build.py",
]
(classes / "META-INF").mkdir(exist_ok=True)
(classes / "META-INF" / "MANIFEST.MF").write_text("\r\n".join(manifest_lines) + "\r\n", encoding="utf-8")

target = dist / "openaugustus-classes.jar"
if target.exists():
    target.unlink()

# Merge classes + resources into a single jar while deduplicating paths and
# keeping the jar valid (the JDK `jar` tool refuses duplicate directory entries).
written = set()
resources = root / "src" / "main" / "resources"
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
    for base in (classes, resources):
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            arcname = path.relative_to(base).as_posix()
            if arcname in written:
                continue
            written.add(arcname)
            out.write(path, arcname)

with zipfile.ZipFile(target) as jar:
    if jar.testzip() is not None:
        raise RuntimeError("Package CRC check failed")

# ---------------------------------------------------------------- natives
natives_dir = dist / "natives"
natives_dir.mkdir(exist_ok=True)
native_names = []
for path in sorted(resources.iterdir()):
    if path.is_file() and path.suffix.lower() in NATIVE_EXTENSIONS:
        shutil.copy2(path, natives_dir / path.name)
        native_names.append(path.name)

# Copy JavaFX native libraries too, so the JavaFX-based launcher UI can load.
fx_native_bin = root / "libs" / "javafx8" / "bin"
if fx_native_bin.is_dir():
    for path in sorted(fx_native_bin.glob("*.dll")):
        shutil.copy2(path, natives_dir / path.name)

# ---------------------------------------------------------------- run script
run_ps1 = dist / "run.ps1"
run_ps1.write_text(
    "param([Parameter(ValueFromRemainingArguments=$true)][string[]]$GameArgs)\n"
    "$ErrorActionPreference = 'Stop'\n"
    "$here = Split-Path -Parent $MyInvocation.MyCommand.Path\n"
    "$root = Split-Path -Parent $here\n"
    "$classpath = @(\n"
    "  (Join-Path $here 'openaugustus-classes.jar'),\n"
    "  (Join-Path $root 'libs\\guava-33.1.0-jre.jar'),\n"
    "  (Join-Path $root 'libs\\augustus-runtime-deps.jar'),\n"
    "  (Join-Path $root 'libs\\commons-lang3-3.3.2.jar'),\n"
    "  (Join-Path $root 'libs\\jinput-2.0.5.jar'),\n"
    "  (Join-Path $root 'libs\\jsr305-3.0.2.jar'),\n"
    "  (Join-Path $root 'libs\\annotations-24.0.1.jar'),\n"
    "  (Join-Path $root 'libs\\javafx8\\lib\\ext\\jfxrt.jar')\n"
    ") -join ';'\n"
    "# Use Zulu 8.0.51 by default: the 8.0.192 ca-fx JRE fails to load the Intel\n"
    "# OpenGL ICD and silently falls back to GDI Generic 1.1 (no hardware GL).\n"
    "$java = $null\n"
    "if ($env:JAVA8_HOME -and (Test-Path (Join-Path $env:JAVA8_HOME 'bin\\java.exe'))) { $java = Join-Path $env:JAVA8_HOME 'bin\\java.exe' }\n"
    "if (-not $java -and (Test-Path 'C:\\Program Files\\Zulu\\zulu-8\\bin\\java.exe')) { $java = 'C:\\Program Files\\Zulu\\zulu-8\\bin\\java.exe' }\n"
    "if (-not $java) { $java = 'java' }\n"
    "$natives = Join-Path $here 'natives'\n"
    "$jvmArgs = @('-cp', $classpath, (\"-Djava.library.path=$natives\"), 'Start')\n"
    "if ($GameArgs) { & $java @jvmArgs @GameArgs } else { & $java @jvmArgs }\n",
    encoding="utf-8",
)

# ---------------------------------------------------------------- report
source_hashes = {}
for directory in (root / "src" / "main" / "java", root / "src" / "main" / "resources", root / "libs"):
    if directory.is_dir():
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path.suffix.lower() != ".jar" and path.name != "THIRDPARTY-NOTICES.txt":
                source_hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()

report = {
    "built_at": datetime.datetime.now().astimezone().isoformat(),
    "jdk": str(jdk),
    "source_files": len(sources),
    "compiled_classes": class_count,
    "jar": str(target),
    "jar_entries": len(written),
    "jar_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    "natives": native_names,
    "main_class": MAIN_CLASS,
    "classpath": LIBS + [JAVAFX_JAR],
    "source_hashes": source_hashes,
}
(dist / "build-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

print("BUILD PASSED:", target, flush=True)
print(str(class_count) + " classes from " + str(len(sources)) + " sources; "
      + str(len(written)) + " jar entries; " + str(len(native_names)) + " natives.", flush=True)
