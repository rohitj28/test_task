#!/usr/bin/env bash
# AI-assisted synthetic reference; Bash 4+, Python 3.10+.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python_bin="${PYTHON_BIN:-python3}"
"$python_bin" -c 'import sys; sys.exit("Python 3.10+ required") if sys.version_info < (3,10) else None'
"$python_bin" -m unittest discover -s . -p 'test_*.py' -v
