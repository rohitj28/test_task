"""AI-assisted synthetic reference; Python 3.11+, offline regression runner."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent

def main():
    return subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT), "-v"], cwd=ROOT, check=False).returncode

if __name__ == "__main__":
    sys.exit(main())
