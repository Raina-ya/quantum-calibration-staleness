"""Conservative abstract triage; never upgrades a record beyond abstract level."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "literature" / "library.csv"

QUANTUM = ("quantum", "qubit", "superconducting", "nisq")
CORE = (
    "calibration",
    "drift",
    "nonstation",
    "time-varying",
    "temporal",
    "recalibr",
    "qubit mapping",
    "noise-aware",
    "hardware-aware",
    "change point",
    "crosstalk",
    "spectator",
    "t1 fluct",
    "two-level system",
)
METHOD = (
    "winner's curse",
    "selection bias",
    "selection optimism",
    "regression to the mean",
    "selective inference",
    "shrinkage",
    "ranking stability",
    "top-k",
    "confidence sequence",
    "anytime-valid",
    "concept drift",
    "partial identification",
    "abstention",
)
OBVIOUSLY_REMOTE = (
    "foodborne",
    "healthcare",
    "full-stack web",
    "cybersecurity",
    "micro-corrosion",
    "grasp perception",
    "noisy videos",
    "gaas quantum wells",
)


def main() -> None:
    with LIBRARY.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0])
    if "screening_reason" not in fields:
        fields.append("screening_reason")

    counts: dict[str, int] = {}
    for row in rows:
        text = f"{row['title']} {row['abstract']}".lower()
        quantum = any(term in text for term in QUANTUM)
        core_hits = sum(term in text for term in CORE)
        method_hits = sum(term in text for term in METHOD)
        remote = any(term in text for term in OBVIOUSLY_REMOTE)
        if remote and not (quantum and core_hits):
            decision, reason = "exclude", "clearly remote application domain"
        elif quantum and core_hits:
            decision, reason = "include", f"quantum + {core_hits} core temporal/calibration terms"
        elif method_hits:
            decision, reason = "adjacent", f"{method_hits} transferable statistical method terms"
        elif quantum:
            decision, reason = "background", "quantum background without direct temporal/selection focus"
        else:
            decision, reason = "exclude", "no direct quantum or transferable-method match"
        row["screening_decision"] = decision
        row["reading_level"] = "abstract"
        row["screening_reason"] = reason
        counts[decision] = counts.get(decision, 0) + 1

    with LIBRARY.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(counts)


if __name__ == "__main__":
    main()
