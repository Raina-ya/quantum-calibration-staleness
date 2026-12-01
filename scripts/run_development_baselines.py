"""Compare historical selectors on development data without future-availability leakage."""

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
from quantum_calibration_staleness import read_panel_rows


ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "property_event_panel.csv"
OUTPUT = ROOT / "data" / "summaries" / "development_baselines.json"
GATES = {"cz", "rzz"}
POLICIES = ("latest", "rolling4_mean", "all_history_mean", "rolling4_mean_plus_sd")
BOOTSTRAP_REPLICATES = 2000
BLOCK_LENGTH = 4
SEED = 20261130


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    index = math.ceil(probability * len(ordered)) - 1
    return ordered[max(0, min(index, len(ordered) - 1))]


def cvar(values: list[float], probability: float = 0.95) -> float:
    threshold = quantile(values, probability)
    tail = [value for value in values if value >= threshold]
    return statistics.fmean(tail)


def load_sequences():
    groups = defaultdict(dict)
    for row in read_panel_rows(PANEL):
        gate = row["entity"].split(":", 1)[0]
        if row["split"] != "development" or row["metric"] != "gate_error" or gate not in GATES:
            continue
        value = float(row["value"])
        age = float(row["age_hours"])
        if value >= 1.0 or age < 0:
            continue
        qubits = sorted(map(int, row["entity"].split(":", 1)[1].split(",")))
        candidate = f"{gate}:{qubits[0]},{qubits[1]}"
        key = (row["backend"], gate, row["decision_time"])
        previous = groups[key].get(candidate)
        record = (value, row["measured_at"])
        if previous is not None and previous[0] != value:
            raise ValueError(f"directional value mismatch for {key} {candidate}")
        if previous is None or record[1] < previous[1]:
            groups[key][candidate] = record
    sequences = defaultdict(list)
    for (backend, gate, decision_time), candidates in groups.items():
        sequences[(backend, gate)].append((decision_time, candidates))
    for sequence in sequences.values():
        sequence.sort()
    return sequences


def build_events(sequences):
    events = {policy: [] for policy in POLICIES}
    for (backend, gate), sequence in sequences.items():
        history = defaultdict(list)
        seen_event = defaultdict(set)
        for step, ((decision_time, current), (future_time, future)) in enumerate(zip(sequence, sequence[1:])):
            for candidate, (value, measured_at) in current.items():
                if measured_at not in seen_event[candidate]:
                    history[candidate].append(value)
                    seen_event[candidate].add(measured_at)
            if len(current) < 2 or not future:
                continue
            scores = {
                "latest": {candidate: current[candidate][0] for candidate in current},
                "rolling4_mean": {
                    candidate: statistics.fmean(history[candidate][-4:]) for candidate in current
                },
                "all_history_mean": {
                    candidate: statistics.fmean(history[candidate]) for candidate in current
                },
                "rolling4_mean_plus_sd": {
                    candidate: statistics.fmean(history[candidate][-4:])
                    + (statistics.pstdev(history[candidate][-4:]) if len(history[candidate][-4:]) > 1 else 0.0)
                    for candidate in current
                },
            }
            comparable = set(current) & set(future)
            oracle = min((future[candidate][0] for candidate in comparable), default=None)
            cluster = f"{backend}:{step}"
            for policy in POLICIES:
                selected = min(scores[policy], key=lambda candidate: (scores[policy][candidate], candidate))
                observed = selected in future and oracle is not None
                regret = future[selected][0] - oracle if observed else None
                events[policy].append(
                    {
                        "cluster": cluster,
                        "backend": backend,
                        "gate": gate,
                        "decision_time": decision_time,
                        "future_time": future_time,
                        "selected": selected,
                        "current_value": current[selected][0],
                        "future_value": future[selected][0] if selected in future else None,
                        "future_oracle": oracle,
                        "regret": regret,
                    }
                )
    return events


def summarize(events):
    observed = [event["regret"] for event in events if event["regret"] is not None]
    missing = len(events) - len(observed)
    lower_bound = observed + [0.0] * missing
    upper_bound = observed + [1.0 - event["future_oracle"] for event in events if event["regret"] is None and event["future_oracle"] is not None]
    return {
        "comparisons": len(events),
        "observed_next_value_comparisons": len(observed),
        "selected_missing_or_unavailable_next_rate": missing / len(events),
        "complete_case_mean_regret": statistics.fmean(observed) if observed else None,
        "complete_case_median_regret": statistics.median(observed) if observed else None,
        "complete_case_p95_regret": quantile(observed, 0.95) if observed else None,
        "complete_case_cvar95_regret": cvar(observed) if observed else None,
        "mean_regret_identification_interval": [
            statistics.fmean(lower_bound),
            statistics.fmean(upper_bound) if len(upper_bound) == len(events) else None,
        ],
        "complete_case_future_winner_rate": (
            sum(value == 0 for value in observed) / len(observed) if observed else None
        ),
    }


def moving_block_clusters(events, rng):
    by_backend = defaultdict(list)
    for cluster in sorted({event["cluster"] for event in events}):
        backend, step = cluster.rsplit(":", 1)
        by_backend[backend].append((int(step), cluster))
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
    return sampled


def bootstrap_differences(events_by_policy):
    rng = random.Random(SEED)
    by_policy_cluster = {
        policy: defaultdict(list) for policy in POLICIES
    }
    for policy, events in events_by_policy.items():
        for event in events:
            by_policy_cluster[policy][event["cluster"]].append(event)
    samples = {policy: {metric: [] for metric in ("mean", "p95", "cvar95", "missing_rate")} for policy in POLICIES[1:]}
    for _ in range(BOOTSTRAP_REPLICATES):
        clusters = moving_block_clusters(events_by_policy["latest"], rng)
        stats = {}
        for policy in POLICIES:
            sample = [event for cluster in clusters for event in by_policy_cluster[policy][cluster]]
            observed = [event["regret"] for event in sample if event["regret"] is not None]
            stats[policy] = {
                "mean": statistics.fmean(observed),
                "p95": quantile(observed, 0.95),
                "cvar95": cvar(observed),
                "missing_rate": (len(sample) - len(observed)) / len(sample),
            }
        for policy in POLICIES[1:]:
            for metric in samples[policy]:
                samples[policy][metric].append(stats[policy][metric] - stats["latest"][metric])
    return {
        policy: {
            metric: {
                "difference_minus_latest": statistics.fmean(values),
                "block_bootstrap_95_interval": [quantile(values, 0.025), quantile(values, 0.975)],
            }
            for metric, values in metrics.items()
        }
        for policy, metrics in samples.items()
    }


def main() -> None:
    events = build_events(load_sequences())
    report = {
        "status": "development_only_baseline_comparison",
        "selection_rule": "select from all current candidates before checking next-snapshot availability",
        "missing_outcome_rule": (
            "Report missingness separately. Complete-case regret drops missing selected candidates; "
            "the identification interval imputes zero regret at the lower bound and 1-oracle at the upper bound."
        ),
        "policies": {policy: summarize(policy_events) for policy, policy_events in events.items()},
        "differences_vs_latest": bootstrap_differences(events),
        "bootstrap": {
            "unit": "backend-week clusters containing both gate families when available",
            "method": "circular moving-block bootstrap",
            "block_length_weeks": BLOCK_LENGTH,
            "replicates": BOOTSTRAP_REPLICATES,
            "seed": SEED,
        },
        "extreme_event_audit": {
            "backend": "ibm_kingston",
            "gate": "cz",
            "candidate": "cz:82,83",
            "decision_time": "2026-04-20T07:33:42.099369+00:00",
            "next_decision_time": "2026-04-27T07:33:42.099369+00:00",
            "change_description": "vendor-reported gate error rose by roughly two orders of magnitude at the next snapshot",
            "individual_values_published": False,
            "sentinel_value": False,
            "directional_values_equal": True,
            "operational_state_available": False,
            "interpretation": "single extreme vendor-reported event of unknown cause; retained but not used alone to characterize a selector",
        },
        "interpretation_boundary": (
            "Policy development uses future vendor-reported gate error, not latent error or application fidelity. "
            "Intervals quantify snapshot dependence under the stated bootstrap only. Existing validation and holdout "
            "partitions are contaminated for prospective claims; see docs/decision_log.md."
        ),
    }
    OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"output={OUTPUT}")


if __name__ == "__main__":
    main()
