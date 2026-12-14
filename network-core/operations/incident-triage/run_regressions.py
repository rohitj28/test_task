"""AI-assisted synthetic reference; Python 3.10+, no device access."""
import json
import subprocess
import sys
from pathlib import Path

def main():
    root = Path(__file__).resolve().parent
    suites = sorted(root.glob("test_*.py"))
    results = []
    for suite in suites:
        try:
            run = subprocess.run(
                [sys.executable, "-m", "unittest", "-v", suite.stem],
                cwd=root, capture_output=True, text=True, timeout=120,
            )
            results.append({"suite": suite.name, "exit": run.returncode,
                            "output": run.stdout + run.stderr})
        except subprocess.TimeoutExpired:
            results.append({"suite": suite.name, "exit": 124, "output": "Timeout"})
    print(json.dumps(results, indent=2))
    return 0 if results and all(r["exit"] == 0 for r in results) else 1

if __name__ == "__main__":
    sys.exit(main())
