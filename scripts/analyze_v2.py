"""Summarise results_v2/eval.csv: means, per-cell verdicts, ablations, seed spread.  uv run python scripts/analyze_v2.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd

from gridflow.scenarios import EVAL_SCENARIOS as SC

M, G = "wait_per_vehicle_s", ["2x2", "3x3", "4x4", "6x6"]
BASES = ["fixed_time", "actuated", "actuated+shield", "max_pressure", "max_pressure+shield"]
OURS, NOSH, LOCAL = "rl_neighbour+shield", "rl_neighbour", "rl_local+shield"


def boot(d, rng, n=5000):
    return np.percentile(rng.choice(d, (n, len(d))).mean(1), [2.5, 97.5])


def main(path="results_v2/eval.csv"):
    d = pd.read_csv(path)
    ep = d.groupby(["controller", "grid", "scenario", "test_seed"], as_index=False)[M].mean()
    L = [f"# Round two results ({len(d)} episodes; wait per vehicle, s)\n", "## Mean by grid\n", "```",
         ep.groupby(["controller", "grid"])[M].mean().unstack().assign(all=ep.groupby("controller")[M].mean()).sort_values("all").round(2).to_string(), "```", "\n## By cell\n", "```",
         ep.groupby(["grid", "scenario", "controller"])[M].mean().unstack().round(1).to_string(), "```"]
    for ours in (OURS, LOCAL):
        for rivals, tag in ((BASES, "best classical in each cell"), (["actuated+shield"], "actuated + shield"), (["actuated"], "actuated")):
            rng, one, two, rows = np.random.default_rng(0), [], [], []
            for g in G:
                for s in SC:
                    c = d[(d.grid == g) & (d.scenario == s)]
                    b = c[c.train_seed < 0].pivot(index="test_seed", columns="controller", values=M)
                    k = min(rivals, key=lambda x: b[x].mean())
                    o = c[c.controller == ours].pivot(index="train_seed", columns="test_seed", values=M)
                    diff = o.values - b[k].reindex(o.columns).values
                    lo, hi = boot(diff.mean(0), rng)
                    v = "better" if hi < 0 else "worse" if lo > 0 else "unclear"
                    i = rng.integers(0, diff.shape[0], (5000, diff.shape[0], 1)); j = rng.integers(0, diff.shape[1], (5000, 1, diff.shape[1]))
                    l2, h2 = np.percentile(diff[i, j].mean((1, 2)), [2.5, 97.5])
                    one.append(v); two.append("better" if h2 < 0 else "worse" if l2 > 0 else "unclear")
                    rows.append(f"| {g} | {s} | {k} | {b[k].mean():.1f} | {o.values.mean():.1f} | {diff.mean():+.1f} [{lo:+.1f}, {hi:+.1f}] | {v} | {two[-1]} |")
            n = lambda x: f"{x.count('better')} better, {x.count('worse')} worse, {x.count('unclear')} unclear"
            L += [f"\n## {ours} vs {tag}\n", f"Test seeds resampled: **{n(one)}**. Training seeds resampled too: **{n(two)}**.\n"]
            if rivals is BASES and ours == OURS:
                L += ["| grid | scenario | best classical | its wait | ours | difference | verdict | with training seeds |", "|---|---|---|---|---|---|---|---|", *rows]
    L += ["\n## Ablations (change when removed, 95% CI over test seeds)\n"]
    rng = np.random.default_rng(1)
    for c, t in ((NOSH, "no shield"), (LOCAL, "no neighbour view")):
        for g in G + ["all"]:
            p = (ep if g == "all" else ep[ep.grid == g]).groupby(["test_seed", "controller"])[M].mean().unstack()
            x = (p[c] - p[OURS]).values; lo, hi = boot(x, rng)
            L.append(f"- {t}, {g}: {p[OURS].mean():.1f} -> {p[c].mean():.1f} ({100 * x.mean() / p[OURS].mean():+.1f}%) [{lo:+.1f}, {hi:+.1f}]")
    L += ["\n## Training seeds (mean over all cells)\n", "```", d[d.train_seed >= 0].groupby(["controller", "train_seed"])[M].mean().unstack().round(2).to_string(), "```"]
    L += ["\n## Phase changes per junction-hour\n", "```", d.groupby("controller").switches_per_node_h.mean().round(0).to_string(), "```"]
    text = "\n".join(L)
    if path == "results_v2/eval.csv":
        open("results_v2/results.md", "w", encoding="utf-8", newline="\n").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
