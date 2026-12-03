#!/usr/bin/env python3
"""Accuracy of RAG + few-shot, and what RAG and the examples each contribute.

Scores the three runs of ``code-policies.script.py`` against the expert coding with the
existing benchmark code (src/scripts/benchmark) and rules (prompt-optimization):

1. Accuracy per run, test / train / all, raw model output and with the R1/R2 rules.
2. Effect of the examples (combined vs. RAG only) and of RAG (combined vs. few-shot only):
   paired difference with 95% bootstrap interval, fixed and broken fields, McNemar tests.
3. Comparison of the combined run with the earlier saved runs (for context only).

All runs are scored on the same policies: those with a document in every run, except where the
token limit was exceeded in any run or RAG found no relevant text (listed in the report). Model
errors count as wrong.

Usage:
    python src/scripts/rag-few-shot-study/benchmark.script.py

Outputs (results/rag-few-shot-study/benchmark/):
    accuracy.md, accuracy.csv, effects.csv   the main report
    errors.csv                               every wrong field per run: expert vs. model value
    comparison/, comparison_rules/           full metrics, chart and McNemar tests, test policies
    earlier_runs/                            combined run vs. saved runs, test policies
    predictions/                             the scored rows, without / with rules
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import full_rag  # noqa: E402
import study  # noqa: E402

EARLIER_RUNS = [
    ("saved RAG2 + rules", study.RESULTS / "baseline" / "retrieved_v2_rag2_document_policies_test_rules.csv"),
    ("saved three-shot", study.RESULTS / "shots3_test_coding.csv"),
    ("saved v1 baseline", study.RESULTS / "baseline" / "retrieved_v1_test.csv"),
]
CONTROLS = {study.RAG_ONLY: "adding the examples", study.FEW_SHOT_ONLY: "adding RAG"}
RAW, RULES = "raw", "rules"
DRAWS, SEED = 2000, 42

CAVEATS = [
    "Test is the independent result. Train is optimistic: prompt v2 was written from train errors. "
    "\"All\" mixes both.",
    "The three runs share policies, cached document text, prompt v2, model and token budget, so a difference to a "
    "control run comes from the part that was left out. A change whose interval includes 0 is not "
    "distinguishable from noise; with about 32 test policies only large effects are visible.",
    "All runs may use up to 24,000 tokens of document text. RAG runs get all relevant chunks of the whole document; "
    "`few-shot only` gets the first tokens. Documents up to 6,000 tokens are sent in full in every run.",
    "Omitting rows removes the longest and some unreadable documents, so the scores describe documents that fit and "
    "can be read.",
    "`earlier_runs/` is context, not a controlled comparison: the saved runs differ in prompt, examples, rules, RAG "
    "version, and the three-shot run often got the expert summary instead of the document.",
]


def run_script(script: Path, *args) -> None:
    subprocess.run([sys.executable, str(script), *map(str, args)], check=True, stdout=subprocess.DEVNULL)


def no_document(row: dict) -> bool:
    return row["input_type"] in ("", "no_text") and not row["model_error"]


def select_rows(results_dir: Path) -> tuple[dict[str, list[dict]], dict[str, set[str]], set[str], dict[str, str]]:
    """All rows per run, rows without a document per run, the scored rows, and {omitted row: reason}."""
    rows, missing, usable = {}, {}, {}
    omitted: dict[str, list[str]] = {}
    for run in study.RUNS:
        path = results_dir / f"{run}.csv"
        if not path.exists():
            raise SystemExit(f"{path} not found. Run code-policies.script.py --run {run} first.")
        rows[run] = study.read_csv(path)
        missing[run] = {row["sheet_row"] for row in rows[run] if no_document(row)}
        usable[run] = {row["sheet_row"] for row in rows[run]} - missing[run]
        wrong = [row["sheet_row"] for row in rows[run]
                 if row["sheet_row"] in usable[run] and not row["model_error"] and not study.is_coded_as(run, row)]
        if wrong:
            raise SystemExit(f"{run}: rows {', '.join(wrong)} were not coded as this run should be. Code them again.")
    models = {row["model"] for run_rows in rows.values() for row in run_rows}
    if len(models) > 1:
        raise SystemExit(f"The runs use different models: {', '.join(sorted(models))}")
    available = set.intersection(*usable.values())
    for run in study.RUNS:
        for row in rows[run]:
            reason = full_rag.omit_reason(row)
            if row["sheet_row"] in available and reason:
                omitted.setdefault(row["sheet_row"], []).append(f"{study.RUNS[run][0]}: {reason}")
    common = available - set(omitted)
    if not common:
        raise SystemExit("No policy is coded in all three runs yet.")
    return rows, missing, common, {row: "; ".join(reasons) for row, reasons in omitted.items()}


def write_predictions(rows: dict[str, list[dict]], common: set[str], folder: Path) -> dict[str, list[tuple[str, Path]]]:
    """Write the scored rows, raw and with rules: {raw/rules: [(run name, path), ...]}."""
    folder.mkdir(parents=True, exist_ok=True)
    paths: dict[str, list[tuple[str, Path]]] = {RAW: [], RULES: []}
    for run, (name, _, _) in study.RUNS.items():
        raw, rules = folder / f"{run}.csv", folder / f"{run}_rules.csv"
        with raw.open("w", newline="", encoding=study.ENCODING) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[run][0]))
            writer.writeheader()
            writer.writerows(row for row in rows[run] if row["sheet_row"] in common)
        run_script(study.SCRIPTS / "prompt-optimization" / "apply-rules.script.py", raw, "--output", rules)
        paths[RAW].append((name, raw))
        paths[RULES].append((name, rules))
    return paths


def evaluate(fb, paths):
    """Frames per (split, variant), accuracy records and effect records."""
    import pandas as pd

    bench = fb.load_benchmark()
    frames, accuracy, effects = {}, [], []
    for split in ("test", "train", "all"):
        for variant, runs in paths.items():
            data, n = fb.load_runs(bench, runs, study.GOLD, None, None if split == "all" else split, study.SPLIT_FILE)
            if not n:
                continue
            frames[split, variant] = data
            fields, _ = fb.field_metrics(bench, data)
            for name, frame in data.items():
                low, high = fb.bootstrap_ci(list(frame["core_score"]), DRAWS, SEED)
                base = {"split": split, "variant": variant, "run": name, "n": n}
                accuracy.append({**base, "field": "core mean", "accuracy": frame["core_score"].mean(),
                                 "ci_low": low, "ci_high": high})
                for _, row in fields[fields.run == name].iterrows():
                    accuracy.append({**base, "field": row["field"], "accuracy": row["accuracy"],
                                     "macro_f1": row["macro_f1"], "jaccard": row.get("jaccard")})
            combined = study.RUNS[study.COMBINED][0]
            for control, effect in CONTROLS.items():
                control_name = study.RUNS[control][0]
                pair = {control_name: data[control_name], combined: data[combined]}
                record = fb.paired(pair, control_name, DRAWS, SEED).iloc[0].to_dict()
                effects.append({"split": split, "variant": variant, "effect": effect, "n": n, **record})
    return frames, pd.DataFrame(accuracy), pd.DataFrame(effects)


def write_errors(fb, frames, path: Path) -> None:
    with path.open("w", newline="", encoding=study.ENCODING) as handle:
        writer = csv.writer(handle)
        writer.writerow(["run", "sheet_row", "Jurisdiction", "Document_full_title", "field", "expert", "model"])
        for name, frame in frames.items():
            for _, row in frame.fillna("").iterrows():
                for field in fb.SINGLE_FIELDS + fb.MULTI_FIELDS:
                    if not row[f"{field}_ok"]:
                        writer.writerow([name, row["sheet_row"], row["Jurisdiction"], row["Document_full_title"],
                                         field, row[f"{field}_gold"], row[f"{field}_pred"]])


def markdown(fb, frames, accuracy, effects, rows, missing, common, omitted) -> str:
    expected = len(study.policies_with_working_pdf())
    names = [name for name, _, _ in study.RUNS.values()]
    splits = [s for s in ("test", "train", "all") if (s, RAW) in frames]
    cell = {(r.split, r.variant, r.run, r.field): r for r in accuracy.itertuples()}
    size = {s: len(frames[s, RAW][names[0]]) for s in splits}
    lines = ["# Accuracy: RAG + few-shot and its control runs", "", f"- Run: {date.today().isoformat()}",
             f"- Scored: **{len(common)}** of {expected} selected policies, the same for every run "
             f"({', '.join(f'{s} {size[s]}' for s in splits)})"]
    for run, (name, _, _) in study.RUNS.items():
        errors = sum(bool(row["model_error"]) for row in rows[run] if row["sheet_row"] in common)
        not_coded = expected - len(rows[run])
        lines.append(f"- {name}: {not_coded} policies not coded yet, {len(missing[run])} without a document"
                     f"{' (rows ' + ', '.join(sorted(missing[run], key=int)) + ')' if missing[run] else ''}, "
                     f"{errors} model errors (counted as wrong)")

    lines.append("- Omitted because the token limit was exceeded or RAG found no relevant text: "
                 f"{len(omitted)} policies (omitted from all runs, so the runs stay comparable)")
    lines += [f"  - row {r}: {omitted[r]}" for r in sorted(omitted, key=int)]
    cut = sum(bool(r.get("document_cut") not in ("", "0")) for r in rows[study.FEW_SHOT_ONLY] if r["sheet_row"] in common)
    lines.append(f"- few-shot only, scored policies whose document was longer than the limit (end not read): {cut}")
    lines += ["", "## Headline: mean exact agreement over the six core fields (95% CI)", "",
              "| Split | Output | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for split in splits:
        for variant in (RAW, RULES):
            cells = [cell[split, variant, name, "core mean"] for name in names]
            lines.append(f"| {split} (n={size[split]}) | {variant} | "
                         + " | ".join(f"**{c.accuracy:.0%}** ({c.ci_low:.0%}–{c.ci_high:.0%})" for c in cells) + " |")

    lines += ["", "## Effect of each part on the core mean of the combined run", "",
              "| Split | Output | Effect of | Compared with | Change | 95% CI | Fixed | Broken |",
              "|---|---|---|---|---|---|---|---|"]
    for row in effects.itertuples():
        star = " *" if row.ci_low > 0 or row.ci_high < 0 else ""
        lines.append(f"| {row.split} | {row.variant} | {row.effect} | {row.reference} | "
                     f"{fb.pp(row.core_change, 1)}{star} | {fb.pp(row.ci_low, 1)} to {fb.pp(row.ci_high, 1)} | "
                     f"{row.core_fixed} | {row.core_broken} |")
    lines += ["", "\\* the interval does not include 0. Fixed / broken: core fields that went wrong → right / "
              "right → wrong in the combined run.", ""]

    for split in splits:
        for metric, title in (("accuracy", "exact agreement"), ("macro_f1", "macro-F1")):
            heads = [f"{name}{' + rules' if v == RULES else ''}" for v in (RAW, RULES) for name in names]
            lines += [f"## {split.capitalize()}: {title} per field", "", "| Field | " + " | ".join(heads) + " |",
                      "|---|" + "---|" * len(heads)]
            for field in fb.SINGLE_FIELDS + fb.MULTI_FIELDS:
                values = [getattr(cell[split, v, name, field], metric) for v in (RAW, RULES) for name in names]
                shown = [f"{x:.0%}" if metric == "accuracy" else f"{x:.2f}" for x in values]
                label = f"**{field}**" if field in fb.CORE_FIELDS else field
                lines.append(f"| {label} | " + " | ".join(shown) + " |")
            lines.append("")
    lines += ["Core fields in bold. Multi-label fields: the whole label set must match.", "",
              "## Core mean by document length (all scored policies, raw output)", "",
              "| Document | n | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    data = frames["all", RAW]
    short = data[study.RUNS[study.COMBINED][0]]["_context"] == "rag+full"
    for label, mask in (("sent in full (up to 6,000 tokens)", short), ("longer, RAG passages", ~short)):
        if mask.any():
            lines.append(f"| {label} | {int(mask.sum())} | "
                         + " | ".join(f"{data[name]['core_score'][mask].mean():.0%}" for name in names) + " |")
    lines += ["", "## How to read this", ""] + [f"- {text}" for text in CAVEATS]
    return "\n".join(lines) + "\n"


def compare(runs: list[tuple[str, Path]], output_dir: Path, significance: bool = True) -> None:
    """The existing comparison scripts on the test policies; the first run is the reference."""
    specs = [arg for name, path in runs for arg in ("--run", f"{name}={path}")]
    benchmark = study.SCRIPTS / "benchmark"
    run_script(benchmark / "final-benchmark.script.py", *specs, "--rows", "none", "--only-split", "test",
               "--output-dir", output_dir)
    if significance:
        run_script(benchmark / "significance.script.py", *specs, "--only-split", "test", "--output-dir", output_dir)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results-dir", type=Path, default=study.STUDY_RESULTS, help="Folder with the three run CSVs")
    args = parser.parse_args(argv)

    rows, missing, common, omitted = select_rows(args.results_dir)
    out = args.results_dir / "benchmark"
    paths = write_predictions(rows, common, out / "predictions")
    fb = study.load_script(study.SCRIPTS / "benchmark" / "final-benchmark.script.py", "final_benchmark")
    frames, accuracy, effects = evaluate(fb, paths)
    accuracy.to_csv(out / "accuracy.csv", index=False, encoding=study.ENCODING)
    effects.to_csv(out / "effects.csv", index=False, encoding=study.ENCODING)
    write_errors(fb, frames["all", RAW], out / "errors.csv")
    report = markdown(fb, frames, accuracy, effects, rows, missing, common, omitted)
    (out / "accuracy.md").write_text(report, encoding="utf-8")
    print(report)

    if ("test", RAW) not in frames:
        print("No test policies coded in all runs yet: comparison skipped.")
        return
    compare(paths[RAW], out / "comparison")
    compare(paths[RULES], out / "comparison_rules")
    combined_raw, combined_rules = paths[RAW][0][1], paths[RULES][0][1]
    compare([("RAG + few-shot + rules", combined_rules), ("RAG + few-shot", combined_raw), *EARLIER_RUNS],
            out / "earlier_runs", significance=False)
    print(f"Wrote {out}/")


if __name__ == "__main__":
    main()
