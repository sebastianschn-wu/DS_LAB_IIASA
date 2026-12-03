#!/usr/bin/env python3
"""Effect of each step against over-labelling, on the same coded rows.

    raw             the coding as it came from the model
    rules           + R1/R2 (prompt-optimization)
    rules+prune     + unknown labels, copied method lists -> Multiple, Broad_method from Specific_method (R3)
    rules+check     rules+prune + quote check of the labels and of a coded target (pruning.py)
    rules+check*    the same, without the check of the target

Rows with an exceeded token limit, or where RAG found no relevant text, are omitted; model errors count as wrong.

Usage: python3 src/scripts/label-check/benchmark.script.py --split train
Output: results/label-check/<split>/benchmark.md
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rag-few-shot-study"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prompt-optimization"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import full_rag  # noqa: E402
import pruning  # noqa: E402
import rules  # noqa: E402
import study  # noqa: E402

DRAWS, SEED = 2000, 42
MAJORITY = "most common train label"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", choices=list(study.RUNS), default=study.COMBINED)
    parser.add_argument("--split", choices=["train", "test", "all"], default="train")
    parser.add_argument("--results-dir", type=Path, default=study.RESULTS / "label-check")
    args = parser.parse_args()
    folder = args.results_dir / args.split
    rows = [r for r in study.read_csv(folder / f"{args.run}.csv") if r["input_type"] not in ("", "no_text") or r["model_error"]]
    omitted = {r["sheet_row"]: reason for r in rows if (reason := full_rag.omit_reason(r))}
    rows = [r for r in rows if r["sheet_row"] not in omitted]
    lines_ = (folder / f"{args.run}_checks.jsonl").read_text(encoding="utf-8").splitlines()
    checks = {(c["sheet_row"], c["coded_at"]): c for c in map(json.loads, lines_)}
    none = {"decision": {}, "main": {}, "error": "no check"}
    check = {r["sheet_row"]: checks.get((r["sheet_row"], r["coded_at"]), none) for r in rows}

    fb = study.load_script(study.SCRIPTS / "benchmark" / "final-benchmark.script.py", "final_benchmark")
    bench = fb.load_benchmark()
    for name in [m for m in sys.modules if m.split(".")[0] in ("constants", "metrics")]:  # folders share these names
        del sys.modules[name]
    baseline = study.load_script(study.SCRIPTS / "baseline" / "baseline.script.py", "baseline_script")
    fl = baseline.load_script(baseline.FIRST_LOOP, "first_loop")
    allowed = fl.load_allowed_values(fl.DEFAULT_SHEET)

    def r12(r): return rules.apply_rules(r, r["Document_full_title"])[0]

    def checked(r, target=True):
        c = check[r["sheet_row"]]
        # rules before and after: the check may remove a target, R2 then sets Other
        return r12(pruning.apply_check(r12(r), c["decision"], c["main"], allowed, target and not rules.is_ndc(r["Document_full_title"])))

    split = {r["sheet_row"]: r["split"] for r in study.read_csv(study.SPLIT_FILE)}
    train = [r for r in study.read_csv(study.GOLD) if split[r["sheet_row"]] == "train"]
    common = {f: statistics.mode(r[f] for r in train) for f in fb.CORE_FIELDS}
    variants = {"raw": lambda r: r, "rules": r12, "rules+prune": lambda r: pruning.apply_rules(r12(r), allowed),
                "rules+check*": lambda r: checked(r, False), "rules+check": checked, MAJORITY: lambda r: {**r, **common}}
    specs = []
    predictions = folder / "predictions"
    predictions.mkdir(exist_ok=True)
    for name, change in variants.items():
        path = predictions / f"{args.run}_{name.replace('*', '_no_target').replace('+', '_').replace(' ', '_')}.csv"
        with path.open("w", newline="", encoding=study.ENCODING) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), extrasaction="ignore")
            writer.writeheader()
            writer.writerows(r if r["model_error"] else change(r) for r in rows)
        specs.append((name, path))
    data, n = fb.load_runs(bench, specs, study.GOLD, None, None, study.SPLIT_FILE)

    gold = {r["sheet_row"]: r for r in study.read_csv(study.GOLD)}
    report = [f"# Over-labelling: effect of each step ({study.RUNS[args.run][0]}, {args.split}, n={n})", "",
              f"Omitted: {len(omitted)} ({', '.join(f'row {k}: {v}' for k, v in omitted.items()) or 'none'}). "
              f"Checks that failed: {sum(bool(c['error']) for c in check.values())}.", "",
              "| Step | Core mean (95% CI) | Change vs. raw (95% CI) | Fixed | Broken | " + " | ".join(fb.CORE_FIELDS)
              + " | labels per policy (instruments / methods) |",
              "|---|---|---|---|---|" + "---|" * (len(fb.CORE_FIELDS) + 1)]
    for name, path in specs:
        frame, coded = data[name], study.read_csv(path)
        low, high = fb.bootstrap_ci(list(frame.core_score), DRAWS, SEED)
        change = "– | – | –"
        if name != "raw":
            p = fb.paired({"raw": data["raw"], name: frame}, "raw", DRAWS, SEED).iloc[0]
            change = f"{fb.pp(p.core_change, 1)} ({fb.pp(p.ci_low, 1)} to {fb.pp(p.ci_high, 1)}) | {p.core_fixed} | {p.core_broken}"
        size = [statistics.mean(len(pruning.split(r[f])) for r in coded) for f in (pruning.INSTRUMENTS, pruning.METHODS)]
        report.append(f"| {name} | {frame.core_score.mean():.1%} ({low:.0%}–{high:.0%}) | {change} | "
                      + " | ".join(f"{frame[f'{f}_ok'].mean():.0%}" for f in fb.CORE_FIELDS) + f" | {size[0]:.2f} / {size[1]:.2f} |")
    size = [statistics.mean(len(pruning.split(gold[r["sheet_row"]][f])) for r in rows) for f in (pruning.INSTRUMENTS, pruning.METHODS)]
    report += ["", f"Expert labels per policy: {size[0]:.2f} instruments, {size[1]:.2f} methods.", ""]
    removed = {f: [0, 0] for f in (pruning.INSTRUMENTS, pruning.METHODS)}
    for r in rows:
        after = checked(r, True)
        before = pruning.apply_rules(r12(r), allowed)
        for f in removed:
            for label in set(pruning.split(before[f])) - set(pruning.split(after[f])):
                removed[f][label in pruning.split(gold[r["sheet_row"]][f])] += 1
    report += [f"Labels the check removed beyond the rules: "
               + "; ".join(f"{f}: {wrong} wrongly coded, {right} that the experts have" for f, (wrong, right) in removed.items()) + "."]
    (folder / "benchmark.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
