import sys
from pathlib import Path

# Ensure `app` package is importable regardless of the cwd pytest is invoked from.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
