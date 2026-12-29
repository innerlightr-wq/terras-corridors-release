"""Run both standalone checks. A failed command or any output change is fatal."""
from pathlib import Path
import subprocess
import sys
from difflib import unified_diff

root = Path(__file__).resolve().parent
runs = [subprocess.run([sys.executable, "-I", str(root / module)], text=True,
                       stdout=subprocess.PIPE, check=True)
        for module in ("certify.py", "examples.py")]
actual = "".join(r.stdout for r in runs)
expected = (root / "expected.txt").read_text(encoding="utf-8")
if expected != actual:
    print("".join(unified_diff(expected.splitlines(True), actual.splitlines(True),
                               fromfile="expected", tofile="observed")))
    raise SystemExit(1)
print(actual, end="")
print("PASS  Transcript matches expected.txt.")
