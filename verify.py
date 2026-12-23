"""Verify the release files, recalculate the paper results, and run the tests."""
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_files():
    manifest = (ROOT / "SHA256SUMS").read_text(encoding="ascii")
    included = set()
    for line in manifest.splitlines():
        expected, name = line.split("  ", 1)
        path = ROOT / name
        if name in included or not path.resolve().is_relative_to(ROOT) or path.is_symlink():
            raise ValueError(f"Invalid entry in SHA256SUMS: {name}")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Missing file or checksum mismatch: {name}")
        included.add(name)
    must_have = {"data/study_o.csv", "data/secondary.csv", "expected/secondary.csv",
                 "expected/summary.json", "expected/reversals.csv", "verify.py",
                 "stopping.py", "restart.py", "reproduce.py", "secondary.py",
                 "tests/test_archive.py", "tests/test_inquiry.py"}
    if not must_have <= included:
        raise ValueError("Incomplete release manifest")
    print(f"Checksums verified for {len(included)} files.", flush=True)


def compare(a, b, where="summary"):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            compare(a[k], b[k], f"{where}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{where}[{i}]")
    elif isinstance(a, float) and isinstance(b, float):
        if not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15):
            raise ValueError(f"Unexpected decimal result at {where}")
    elif type(a) is not type(b) or a != b:
        raise ValueError(f"Mismatch at {where}")


def main():
    if not __debug__ or sys.version_info < (3, 9):
        raise SystemExit("Use Python 3.9 or newer with assertions enabled.")
    check_files()
    for args in (["reproduce.py"], ["secondary.py"], ["restart.py"],
                 ["-m", "unittest", "discover", "-s", "tests", "-v"]):
        subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)
    expected, actual = ROOT / "expected", ROOT / "results"
    compare(*(json.loads((folder / "summary.json").read_text(encoding="ascii"))
              for folder in [expected, actual]))
    for name in ["reversals.csv", "secondary.csv"]:
        if (actual / name).read_bytes() != (expected / name).read_bytes():
            raise ValueError(f"Unexpected result in {name}")
    print("PASS. Three reference outputs matched and all checks completed.")


if __name__ == "__main__":
    main()
