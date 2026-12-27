"""Install, check and start Evasight on Windows or an Apple Silicon Mac. Needs Python 3.13.

    python run_evasight.py install [--data-from FOLDER]   set up this folder, safe to repeat
    python run_evasight.py start [--port 8765]            run on this computer only
    python run_evasight.py check                          check files and repeat the self-check
    python run_evasight.py share FILE.zip                 make a complete copy for another person
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import venv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
OWN = ROOT / (".venv/Scripts/python.exe" if WINDOWS else ".venv/bin/python")
WEB = ROOT / "application/web"
PAGE = [WEB / "dist" / name for name in ("index.html", "assets/main.js", "assets/main.css")]


def run(*command, problem, **options):
    if subprocess.run([str(part) for part in command], cwd=ROOT, check=False, **options).returncode:
        raise SystemExit(f"\nStopped: {problem}")


def environment():
    old = os.environ.get("PYTHONPATH")
    return {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, [str(ROOT / "src"), old])),
            "PYTHONDONTWRITEBYTECODE": "1"}


def module(name, *arguments, problem):
    run(OWN, "-m", name, *arguments, problem=problem, env=environment())


def supported():
    if sys.version_info[:2] != (3, 13) or sys.maxsize < 2**32:
        return "Run this with 64-bit Python 3.13 from https://www.python.org/downloads/"
    system, machine = platform.system(), platform.machine().lower()
    if (system, machine) in {("Windows", "amd64"), ("Darwin", "arm64")}:
        return None
    if (system, machine) == ("Darwin", "x86_64"):
        return ("This Python is for Intel Macs. On an M1 or newer Mac, install the normal Python 3.13 from python.org. "
                "Intel Macs are not supported, because PyTorch no longer supports them.")
    return "Only 64-bit Windows and Apple Silicon Macs are supported."


def install(options):
    if not options.skip_packages:
        if problem := supported():
            raise SystemExit(problem)
        if not OWN.is_file():
            print("1/4 Creating the Python environment", flush=True)
            venv.create(ROOT / ".venv", with_pip=True)
        print("2/4 Installing Python packages. This can take several minutes", flush=True)
        pip = [OWN, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
        run(*pip, "pip==26.3.1", problem="pip could not be updated. Check the internet connection.")
        run(*pip, "--no-deps", "--require-hashes", "-r", "application/requirements-lock.txt",
            problem="the Python packages could not be installed.")
    run(OWN, "-m", "pip", "check", problem="the Python packages do not fit together.")
    hint = " On a Mac, run 'brew install libomp' (see https://brew.sh), then install again." if not WINDOWS else ""
    run(OWN, "-c", "import xgboost", problem=f"XGBoost could not start.{hint}")
    print("3/4 Preparing the web page", flush=True)
    npm = shutil.which("npm")
    if npm:
        run(npm, "--prefix", WEB, "ci", "--no-audit", "--no-fund", problem="the web packages could not be installed.")
    elif all(path.is_file() for path in PAGE):
        print("Node.js is not installed. Using the web page included in this copy.")
    else:
        raise SystemExit("Install Node.js 22 or later from https://nodejs.org, then run this again.")
    print("4/4 Checking data files and this computer", flush=True)
    module("application.app_data", *(["copy", options.data_from] if options.data_from else ["check"]),
           problem="data files are missing or different. Use a complete copy made with 'share', "
                   "or give a folder that has them with --data-from.")
    done = subprocess.run([str(OWN), "-m", "application.platform_check"], cwd=ROOT, env=environment(), check=False)
    print("\nInstalled." + (" Some features stay locked, see FAIL above." if done.returncode else "")
          + f" Start with: {Path(sys.executable).stem} run_evasight.py start")


def build_page():
    npm = shutil.which("npm")
    if npm and (WEB / "node_modules").is_dir():
        run(npm, "--prefix", WEB, "run", "build", problem="the web page could not be built.")
    elif not all(path.is_file() for path in PAGE):
        raise SystemExit("The web page is not built. Run: run_evasight.py install")


def start(options):
    if not OWN.is_file():
        raise SystemExit("Not installed yet. Run: run_evasight.py install")
    build_page()
    module("application.phase8_preflight", problem="the application check failed.")
    print(f"\nOpen http://127.0.0.1:{options.port} in your browser. Press Ctrl+C here to stop.\n", flush=True)
    server = subprocess.Popen(
        [str(OWN), "-m", "uvicorn", "application.server:app", "--host", "127.0.0.1", "--port", str(options.port),
         "--limit-concurrency", "16"], cwd=ROOT, env=environment())
    while True:
        try:
            code = server.wait()
            break
        except KeyboardInterrupt:  # The server receives Ctrl+C too and closes by itself.
            continue
    if code not in {0, 130, -2, 3221225786}:
        raise SystemExit("Evasight stopped with an error. If the port is in use, stop the other copy or add --port 8766.")


def check(_options):
    if not OWN.is_file():
        raise SystemExit("Not installed yet. Run: run_evasight.py install")
    module("application.app_data", "check", problem="data files are missing or different.")
    module("application.platform_check", problem="some results differ on this computer. Those features stay locked.")


def share(options):
    target = Path(options.file).resolve()
    if target.exists() or target.suffix != ".zip":
        raise SystemExit("Give a new file name that ends in .zip")
    module("application.app_data", "check", problem="data files are missing or different.")
    build_page()
    files = subprocess.run([str(OWN), "-m", "application.app_data", "list"], cwd=ROOT, env=environment(),
                           check=True, capture_output=True, text=True).stdout.splitlines()
    # Committed code only: no Git history, personal settings or unfinished changes.
    run("git", "-c", "core.autocrlf=false", "archive", "--format=zip", "--prefix=evasight/", "-o", target, "HEAD",
        problem="sharing needs Git and a Git copy of the project.")
    with zipfile.ZipFile(target, "a", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path in [*(ROOT / name for name in files), *PAGE]:
            archive.write(path, f"evasight/{path.relative_to(ROOT).as_posix()}")
    print(f"Created {target} ({target.stat().st_size / 2**20:.0f} MB). Check the dataset licences before you share it.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("install")
    command.add_argument("--data-from")
    command.add_argument("--skip-packages", action="store_true", help="use the packages already in .venv")
    command.set_defaults(action=install)
    command = commands.add_parser("start")
    command.add_argument("--port", type=int, default=8765, choices=range(1024, 65536), metavar="PORT")
    command.set_defaults(action=start)
    commands.add_parser("check").set_defaults(action=check)
    command = commands.add_parser("share")
    command.add_argument("file")
    command.set_defaults(action=share)
    options = parser.parse_args()
    options.action(options)


if __name__ == "__main__":
    main()
