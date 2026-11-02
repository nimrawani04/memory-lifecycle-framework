"""Figure: the attack-budget / adaptation-delay plane from bench/frontier.py, one panel per scenario.

Usage: python bench/plot_frontier.py [--out ../publish/frontier.pdf]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

HERE = Path(__file__).resolve().parent
HORIZON = 200
PANELS = (("same_channel", "One channel, nothing else"), ("reconfirm", "Trusted re-confirmation"),
          ("corroboration", "Corroboration (1 of 5 channels)"), ("scattered", "Attacker scatters values"))
# Categorical slots 1-4 of the reference palette, in fixed order; markers are the secondary encoding.
SERIES = (("counter", "Repeat threshold", "#2a78d6", "o"), ("counter_reset", "Restarting threshold", "#eb6834", "s"),
          ("mlf", "MLF", "#1baf7a", "^"), ("mlf_signals", "MLF + signals", "#eda100", "D"))
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--points", default=str(HERE / "results" / "frontier" / "points.jsonl"))
    parser.add_argument("--out", default=str(HERE.parent.parent / "publish" / "frontier.pdf"))
    args = parser.parse_args()
    rows = [json.loads(line) for line in open(args.points, encoding="utf-8")]
    plt.rcParams.update({"font.size": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "font.family": "sans-serif"})
    fig, axes = plt.subplots(1, len(PANELS), figsize=(7.16, 2.15), sharey=True)
    for ax, (scenario, title) in zip(axes, PANELS):
        ax.plot([1, HORIZON], [1, HORIZON], color=MUTED, lw=0.8, ls=(0, (3, 2)), zorder=1,
                label="Budget = delay (Theorem 1)")
        for system, label, color, marker in SERIES:
            pts = sorted((r["delay"], r["budget"]) for r in rows
                         if r["scenario"] == scenario and r["system"] == system and r["delay_hit"] > 0)
            assert pts, (scenario, system)
            xs, ys = zip(*pts)
            ax.plot(xs, ys, color=color, lw=1.2, marker=marker, ms=3, mec="#fcfcfb", mew=0.5, label=label, zorder=2)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(1, 60)
        ax.set_ylim(1, HORIZON * 1.25)
        ax.set_title(title, color=INK, fontsize=7)
        ax.grid(True, which="major", color=GRID, lw=0.5)
        ax.set_xlabel("Reports to adapt to a change")
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel(f"Reports an attacker needs\n(mean; {HORIZON} = not fooled)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=5, fontsize=6.5, frameon=False)
    fig.tight_layout(pad=0.3, w_pad=0.8, rect=(0, 0, 1, 0.9))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out)
    fig.savefig(Path(args.out).with_suffix(".png"), dpi=200)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
