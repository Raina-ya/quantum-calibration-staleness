"""Run mixed-age selection sensitivity on development snapshots only."""

from __future__ import annotations

import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

try:
    from scripts import _bootstrap  # noqa: F401  (imported as package, e.g. from tests)
except ImportError:
    import _bootstrap  # noqa: F401  (run as `python scripts/<name>.py`)
from quantum_calibration_staleness import candidate_set, read_panel_rows, unique_robust_winner


ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "property_event_panel.csv"
DYNAMICS = ROOT / "data" / "summaries" / "development_dynamics.json"
OUTPUT = ROOT / "data" / "summaries" / "development_selection_sensitivity.json"
GATES = {"cz", "rzz"}
BOOTSTRAP_REPLICATES = 2000
BLOCK_LENGTH = 4
SEED = 20261130
UNAVAILABLE_THRESHOLD = 1.0


def quantile(values, probability):
    ordered = sorted(values)
    index = math.ceil(probability * len(ordered)) - 1
    return ordered[max(0, min(index, len(ordered) - 1))]


def cvar(values, probability=0.95):
    threshold = quantile(values, probability)
    return statistics.fmean(value for value in values if value >= threshold)


def bootstrap_differences(records_by_label, baseline_label="e0__d0"):
    rng = random.Random(SEED)
    by_label_cluster = {label: defaultdict(list) for label in records_by_label}
    for label, records in records_by_label.items():
        for record in records:
            by_label_cluster[label][record["cluster"]].append(record["regret"])
    by_backend = defaultdict(list)
    for cluster in sorted(by_label_cluster[baseline_label]):
        backend, step = cluster.rsplit(":", 1)
        by_backend[backend].append((int(step), cluster))
    draws = {
        label: {metric: [] for metric in ("mean", "p95", "cvar95")}
        for label in records_by_label
        if label != baseline_label
    }
    for _ in range(BOOTSTRAP_REPLICATES):
        sampled = []
        for clusters in by_backend.values():
            ordered = [cluster for _, cluster in sorted(clusters)]
            backend_sample = []
            while len(backend_sample) < len(ordered):
                start = rng.randrange(len(ordered))
                backend_sample.extend(
                    ordered[(start + offset) % len(ordered)] for offset in range(BLOCK_LENGTH)
                )
            sampled.extend(backend_sample[: len(ordered)])
        baseline = [value for cluster in sampled for value in by_label_cluster[baseline_label][cluster]]
        baseline_stats = {
            "mean": statistics.fmean(baseline),
            "p95": quantile(baseline, 0.95),
            "cvar95": cvar(baseline),
        }
        for label in draws:
            values = [value for cluster in sampled for value in by_label_cluster[label][cluster]]
            current = {
                "mean": statistics.fmean(values),
                "p95": quantile(values, 0.95),
                "cvar95": cvar(values),
            }
            for metric in current:
                draws[label][metric].append(current[metric] - baseline_stats[metric])
    return {
        label: {
            metric: {
                "difference_minus_baseline": statistics.fmean(values),
                "block_bootstrap_95_interval": [quantile(values, 0.025), quantile(values, 0.975)],
            }
            for metric, values in metrics.items()
        }
        for label, metrics in draws.items()
    }


def load_groups():
    """Development-only coupler groups keyed by (backend, decision_time, gate)."""
    groups = defaultdict(dict)
    cutoff_violations = 0
    unavailable = 0
    for row in read_panel_rows(PANEL):
        gate = row["entity"].split(":", 1)[0]
        if row["split"] != "development" or row["metric"] != "gate_error" or gate not in GATES:
            continue
        age = float(row["age_hours"])
        value = float(row["value"])
        if age < 0:
            cutoff_violations += 1
            continue
        if value >= UNAVAILABLE_THRESHOLD:
            unavailable += 1
            continue
        key = (row["backend"], row["decision_time"], gate)
        qubits = row["entity"].split(":", 1)[1].split(",")
        candidate = f"{gate}:{','.join(map(str, sorted(map(int, qubits))))}"
        previous = groups[key].get(candidate)
        if previous is not None and previous[0] != value:
            raise ValueError(f"directional records disagree for {key} {candidate}")
        if previous is None or age > previous[1]:
            # Older directional measurement time is used conservatively.
            groups[key][candidate] = (value, age, row["measured_at"])
    return groups, cutoff_violations, unavailable


def half_width(error_bound, drift_rate, age):
    return error_bound + drift_rate * age


def main() -> None:
    dynamics = json.loads(DYNAMICS.read_text(encoding="utf-8"))
    gate_dynamics = dynamics["metrics"]["gate_error"]
    slopes = gate_dynamics["absolute_reported_change_per_hour"]
    changes = gate_dynamics["absolute_reported_change"]
    # |Y_t - Y_s| <= 2e under pure benchmark error, so half of an observed-change
    # quantile anchors e. These are sensitivity anchors, not estimated bounds.
    error_grid = {"e0": 0.0, "e_med": changes["median"] / 2, "e_p90": changes["p90"] / 2}
    drift_grid = {"d0": 0.0, "d_med": slopes["median"], "d_p90": slopes["p90"], "d_p99": slopes["p99"]}
    scenarios = {
        f"{e_label}__{d_label}": (e_value, d_value)
        for e_label, e_value in error_grid.items()
        for d_label, d_value in drift_grid.items()
    }
    groups, cutoff_violations, unavailable = load_groups()

    sequences = defaultdict(list)
    for (backend, decision_time, gate), candidates in groups.items():
        sequences[(backend, gate)].append((decision_time, candidates))
    for sequence in sequences.values():
        sequence.sort()

    # Outcome-reuse audit: is the selected candidate's next-snapshot value a new measurement?
    reuse = {"comparisons": 0, "selected_outcome_is_reused_measurement": 0}
    for sequence in sequences.values():
        for (_, current), (_, future) in zip(sequence, sequence[1:]):
            if len(current) < 2:
                continue
            selected = min(current, key=lambda name: (current[name][0], name))
            if selected not in future:
                continue
            reuse["comparisons"] += 1
            reuse["selected_outcome_is_reused_measurement"] += future[selected][2] == current[selected][2]
    reuse["rate"] = reuse["selected_outcome_is_reused_measurement"] / reuse["comparisons"]

    results = {}
    regret_records = {}
    for label, (error_bound, drift_rate) in scenarios.items():
        changed = unique = analyzed = 0
        sizes = []
        by_gate = defaultdict(lambda: {"analyzed": 0, "changed": 0, "unique": 0, "sizes": []})
        for (_, _, gate), candidates in groups.items():
            if len(candidates) < 2:
                continue
            analyzed += 1
            naive = min(candidates, key=lambda name: (candidates[name][0], name))
            penalized = min(
                candidates,
                key=lambda name: (candidates[name][0] + half_width(error_bound, drift_rate, candidates[name][1]), name),
            )
            intervals = {
                name: (value - half_width(error_bound, drift_rate, age), value + half_width(error_bound, drift_rate, age))
                for name, (value, age, _) in candidates.items()
            }
            robust = candidate_set(intervals)
            winner = unique_robust_winner(intervals)
            changed += penalized != naive
            unique += winner is not None
            sizes.append(len(robust))
            gate_result = by_gate[gate]
            gate_result["analyzed"] += 1
            gate_result["changed"] += penalized != naive
            gate_result["unique"] += winner is not None
            gate_result["sizes"].append(len(robust))

        future_regrets = []
        fresh_outcome_regrets = []
        future_missing = future_comparisons = certified_decisions = 0
        certified_future_regrets = []
        records = []
        for (backend, _gate), sequence in sequences.items():
            for step, ((_, current), (_, future)) in enumerate(zip(sequence, sequence[1:])):
                if len(current) < 2 or not future:
                    continue
                selected = min(
                    current,
                    key=lambda name: (current[name][0] + half_width(error_bound, drift_rate, current[name][1]), name),
                )
                future_comparisons += 1
                current_intervals = {
                    name: (value - half_width(error_bound, drift_rate, age), value + half_width(error_bound, drift_rate, age))
                    for name, (value, age, _) in current.items()
                }
                certified = unique_robust_winner(current_intervals)
                certified_decisions += certified is not None
                comparable = set(current) & set(future)
                if selected not in future or not comparable:
                    future_missing += 1
                    continue
                oracle = min(future[name][0] for name in comparable)
                regret = future[selected][0] - oracle
                future_regrets.append(regret)
                if future[selected][2] != current[selected][2]:
                    fresh_outcome_regrets.append(regret)
                records.append({"cluster": f"{backend}:{step}", "regret": regret})
                if certified is not None and certified in future:
                    certified_future_regrets.append(future[certified][0] - oracle)
        results[label] = {
            "benchmark_error_bound": error_bound,
            "drift_rate_per_hour": drift_rate,
            "snapshot_gate_groups": analyzed,
            "penalized_selector_change_rate": changed / analyzed,
            "robust_unique_winner_rate": unique / analyzed,
            "median_candidate_set_size": statistics.median(sizes),
            "next_snapshot_comparisons": future_comparisons,
            "selected_candidate_missing_or_unavailable_next_rate": future_missing / future_comparisons,
            "mean_future_reported_regret": statistics.fmean(future_regrets),
            "median_future_reported_regret": statistics.median(future_regrets),
            "mean_future_reported_regret_fresh_outcomes_only": (
                statistics.fmean(fresh_outcome_regrets) if fresh_outcome_regrets else None
            ),
            "fresh_outcome_count": len(fresh_outcome_regrets),
            "certified_next_snapshot_coverage": certified_decisions / future_comparisons,
            "certified_mean_future_reported_regret": (
                statistics.fmean(certified_future_regrets) if certified_future_regrets else None
            ),
            "by_gate": {
                gate: {
                    "snapshot_groups": values["analyzed"],
                    "selector_change_rate": values["changed"] / values["analyzed"],
                    "unique_winner_rate": values["unique"] / values["analyzed"],
                    "median_candidate_set_size": statistics.median(values["sizes"]),
                }
                for gate, values in sorted(by_gate.items())
            },
        }
        regret_records[label] = records
    report = {
        "status": "development_only_sensitivity_not_a_certificate",
        "uncertainty_model": "half_width = e + d * evidence_age_hours (rectangular, per coupler)",
        "error_grid_anchor": "half of development absolute reported-change quantiles (|Y_t-Y_s|<=2e under pure benchmark error)",
        "drift_grid_anchor": "development absolute reported-change-per-hour quantiles",
        "why_not_e0_only": (
            "If successive changes are dominated by benchmark error, dividing them by elapsed hours yields a small "
            "per-hour rate, and d*age then makes recently measured components look almost certain. A nonzero e "
            "term prevents freshness from being mistaken for precision."
        ),
        "cutoff_violation_rows_excluded": cutoff_violations,
        "unavailable_rows_excluded": unavailable,
        "outcome_reuse_audit_latest_selector": reuse,
        "results": results,
        "differences_vs_e0_d0": bootstrap_differences(regret_records, baseline_label="e0__d0"),
        "bootstrap": {
            "unit": "backend-week clusters containing both gate families when available",
            "method": "circular moving-block bootstrap",
            "block_length_weeks": BLOCK_LENGTH,
            "replicates": BOOTSTRAP_REPLICATES,
            "seed": SEED,
        },
        "interpretation_boundary": (
            "Observed-change quantiles anchor a sensitivity grid; they are not identified error or drift bounds. "
            "The current later partitions are contaminated for prospective claims after a documented "
            "one-coupler display incident; see docs/decision_log.md."
        ),
    }
    OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"groups={len(groups)} scenarios={len(scenarios)} output={OUTPUT}")


if __name__ == "__main__":
    main()
