"""Compare reproducibility JSON with strict structure and tolerant floats."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def differences(left, right, *, abs_tol: float, rel_tol: float, path: str = "$") -> list[str]:
    if isinstance(left, dict) and isinstance(right, dict):
        out = []
        for key in sorted(set(left) | set(right)):
            if key == "generated_at":
                continue
            if key not in left or key not in right:
                out.append(f"{path}.{key}: missing from one file")
            else:
                out.extend(
                    differences(left[key], right[key], abs_tol=abs_tol, rel_tol=rel_tol, path=f"{path}.{key}")
                )
        return out
    if isinstance(left, list) and isinstance(right, list):
        if len(left) != len(right):
            return [f"{path}: lengths differ ({len(left)} != {len(right)})"]
        out = []
        for index, (left_item, right_item) in enumerate(zip(left, right)):
            out.extend(
                differences(
                    left_item,
                    right_item,
                    abs_tol=abs_tol,
                    rel_tol=rel_tol,
                    path=f"{path}[{index}]",
                )
            )
        return out
    if type(left) is not type(right):
        return [f"{path}: types differ ({type(left).__name__} != {type(right).__name__})"]
    if isinstance(left, float):
        return [] if math.isclose(left, right, abs_tol=abs_tol, rel_tol=rel_tol) else [f"{path}: {left} != {right}"]
    return [] if left == right else [f"{path}: {left!r} != {right!r}"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--abs-tol", type=float, default=1e-15)
    parser.add_argument("--rel-tol", type=float, default=1e-12)
    args = parser.parse_args()
    left = json.loads(args.left.read_text(encoding="utf-8"))
    right = json.loads(args.right.read_text(encoding="utf-8"))
    found = differences(left, right, abs_tol=args.abs_tol, rel_tol=args.rel_tol)
    if found:
        print("DIFFERENT")
        for item in found[:100]:
            print(item)
        return 1
    print(f"EQUIVALENT (ignoring generated_at; abs_tol={args.abs_tol:g}, rel_tol={args.rel_tol:g})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
