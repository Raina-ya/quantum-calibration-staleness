"""Compare two timestamp-audit JSON files, ignoring only run-time metadata.

Ignored keys: generated_at. Everything else, including input_scope.projection_sha256,
must match exactly; floats are compared exactly unless --float-tolerance is given.
Exit code 0 = identical, 1 = differences (listed, at most --max-diffs).

    python scripts/compare_audit_outputs.py data/summaries/timestamp_integrity_audit_development.json new.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

IGNORED = {"generated_at"}


def diff(a, b, path="$", tolerance=0.0, out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted((set(a) | set(b)) - IGNORED):
            if key not in a or key not in b:
                out.append(f"{path}.{key}: present in only one file")
            else:
                diff(a[key], b[key], f"{path}.{key}", tolerance, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", tolerance, out)
    elif isinstance(a, float) and isinstance(b, float) and tolerance > 0:
        if abs(a - b) > tolerance:
            out.append(f"{path}: {a!r} != {b!r}")
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("reference")
    parser.add_argument("candidate")
    parser.add_argument("--float-tolerance", type=float, default=0.0)
    parser.add_argument("--max-diffs", type=int, default=30)
    args = parser.parse_args()
    a = json.loads(Path(args.reference).read_text(encoding="utf-8"))
    b = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    differences = diff(a, b, tolerance=args.float_tolerance)
    if not differences:
        print("IDENTICAL (ignoring generated_at)")
        return 0
    print(f"{len(differences)} difference(s):")
    for line in differences[: args.max_diffs]:
        print("  " + line)
    return 1


if __name__ == "__main__":
    sys.exit(main())
