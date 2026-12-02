"""Figure: F3 by family and window, from frozen summary JSONs only (no panel access).
python results/paper_draft/make_f3_window_figure.py  -> figures/f3_by_window.pdf/.png
Windows are shown side by side, never pooled. Forward is added automatically once its summary exists."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = [("development", "f3_tables_development.json", "#8a8a8a"),
           ("backcast (blind)", "f3_tables_backcast_blind.json", "#2f6db5"),
           ("forward (blind)", "f3_tables_forward_blind.json", "#c2571a")]
FAMILIES = [("cz|gate_error", "CZ"), ("rzz|gate_error", "RZZ"), ("qubit|T1", "T1"),
            ("qubit|T2", "T2"), ("qubit|readout_error", "Readout")]

data = []
for name, f, color in WINDOWS:
    p = ROOT / "data" / "summaries" / f
    if p.exists():
        rows = {r["family"]: r for r in json.loads(p.read_text(encoding="utf-8"))["rows"] if r["backend"] == "all_backends"}
        data.append((name, rows, color))

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
width = 0.8 / len(data)
for ax, stat, scale, label in ((axes[0], "median_u_h", 1, "median understatement u (h)"),
                               (axes[1], "share_u_gt_24h", 100, "appearances with u > 24 h (%)")):
    for i, (name, rows, color) in enumerate(data):
        xs, ys, lo, hi = [], [], [], []
        for j, (fam, _) in enumerate(FAMILIES):
            r = rows[fam]
            y = r[stat] * scale
            a, b = (v * scale for v in r["interval_95"][stat])
            xs.append(j + (i - (len(data) - 1) / 2) * width); ys.append(y); lo.append(y - a); hi.append(b - y)
        ax.bar(xs, ys, width, color=color, label=name, yerr=[lo, hi], capsize=2, error_kw={"lw": 0.8})
    ax.set_xticks(range(len(FAMILIES)), [f for _, f in FAMILIES])
    ax.set_ylabel(label)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", lw=0.4, alpha=0.5)
    ax.set_axisbelow(True)
axes[0].legend(frameon=False, fontsize=8)
fig.tight_layout()
out = ROOT / "figures" / "f3_by_window"
fig.savefig(out.with_suffix(".pdf")); fig.savefig(out.with_suffix(".png"), dpi=200)
print("wrote", out.with_suffix(".pdf").relative_to(ROOT), "windows:", [d[0] for d in data])
