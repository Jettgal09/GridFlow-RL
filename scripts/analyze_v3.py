"""Summarise results_v3/eval.csv with the round-two analysis, plus round two vs round three test seeds.
  uv run python scripts/analyze_v3.py   # -> results_v3/results.md"""
import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

import analyze_v2

M = "wait_per_vehicle_s"


def main(path="results_v3/eval.csv"):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        analyze_v2.main(path)
    text = buf.getvalue().replace("# Round two results", "# Round three results: round-two agents on new test seeds 60000-60009", 1)
    a, b = pd.read_csv("results_v2/eval.csv"), pd.read_csv(path)
    rows = []
    for tag, d in (("round two (seeds 50000-50009)", a), ("round three (seeds 60000-60009)", b)):
        ep = d.groupby(["controller", "grid", "scenario", "test_seed"], as_index=False)[M].mean()
        s = ep.groupby("controller")[M].mean()
        rows.append(s.rename(tag))
    t = pd.concat(rows, axis=1).sort_values(rows[-1].name).round(2)
    text += "\n## Same agents, two sets of test seeds (mean over all 24 cells)\n\n```\n" + t.to_string() + "\n```\n"
    open("results_v3/results.md", "w", encoding="utf-8", newline="\n").write(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
