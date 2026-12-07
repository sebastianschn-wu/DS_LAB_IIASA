#!/usr/bin/env python3
"""Does the updated LLM codebook (v3, Draft v0.3) code better than the original codebook (v2)?

Compares each study run (RAG + few-shot, RAG only, few-shot only) coded with prompt v2 (original
codebook + v2 clarifications, ``results/rag-few-shot-study-full/``) and with prompt v3 (Elina's
updated codebook, ``results/rag-few-shot-study-codebook-v3/``). Only runs that exist in both
folders are compared, so coding just ``--run combined`` with v3 is enough.

Same policies for both: rows coded in both versions, minus rows that either version omits
(token limit exceeded, RAG found no relevant text, no document). Model errors count as wrong.

Reported for test (the independent result), train and all, raw and with the R1/R2 rules:
* core mean over the six core fields, exact agreement and with Jaccard for the multi-label fields
  (Broad_method, Specific_method, Instrument_type: partial overlap instead of all-or-nothing),
  with 95% bootstrap intervals, and the paired change v3 - v2 with its interval;
* per field: exact agreement (and Jaccard for multi-label fields), fixed / broken policies;
* Elina's two focus dimensions: Demand (precision, recall, F1 of Value_chain_focus = Demand) and
  Instrument_type (exact, Jaccard, labels per policy against the experts' count).

Note: the expert coding was made with the original codebook. Where v3 deliberately changes a
convention (e.g. explicit CDR targets are Demand), lower agreement can mean the gold standard
follows the old rule, not that v3 codes worse; ``disagreements.csv`` lists every changed field
for expert review.

Usage:
    python src/scripts/rag-few-shot-study/compare-codebooks.script.py

Outputs (results/rag-few-shot-study-codebook-v3/comparison/):
    codebook_comparison.md, codebook_comparison.csv, disagreements.csv
"""

from __future__ import annotations

import argparse
import csv
import random
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import full_rag  # noqa: E402
import study  # noqa: E402

sys.path.append(str(study.SCRIPTS / "benchmark"))
from metrics import jaccard, label_set, single_label  # noqa: E402

OLD_DIR = study.STUDY_RESULTS
NEW_DIR = study.RESULTS / "rag-few-shot-study-codebook-v3"
CORE = ["Policy_scope", "Value_chain_focus", "Instrument_broad", "Broad_method", "Specific_method",
        "Instrument_type"]
MULTI = {"Broad_method", "Specific_method", "Instrument_type"}
EXTRA = ["Target_type", "Target_binding", "compliance_market_type"]
SPLITS = ["test", "train", "all"]
DRAWS, SEED = 2000, 42
RULES_SCRIPT = study.SCRIPTS / "prompt-optimization" / "apply-rules.script.py"


def exact(field: str, gold: str, pred: str) -> float:
    if field in MULTI:
        return float(label_set(gold) == label_set(pred))
    return float(single_label(gold) == single_label(pred))


def overlap(field: str, gold: str, pred: str) -> float:
    """Jaccard for multi-label fields, exact match otherwise."""
    if field in MULTI:
        return jaccard(label_set(gold), label_set(pred))
    return exact(field, gold, pred)


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values) if values else float("nan")


def bootstrap(values: list[float]) -> tuple[float, float]:
    if not values:
        return float("nan"), float("nan")
    rng = random.Random(SEED)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS))
    return means[int(0.025 * DRAWS)], means[int(0.975 * DRAWS) - 1]


def omitted(row: dict) -> str:
    if full_rag.omit_reason(row):
        return full_rag.omit_reason(row)
    if row.get("input_type") in ("", "no_text") and not row.get("model_error"):
        return "no document"
    return ""


def prepare(run: str, out: Path) -> tuple[dict, dict, dict[str, str]]:
    """Scored rows of one run in both versions, raw and with rules: {version: {variant: {row: dict}}}."""
    old = {r["sheet_row"]: r for r in study.read_csv(OLD_DIR / f"{run}.csv")}
    new = {r["sheet_row"]: r for r in study.read_csv(NEW_DIR / f"{run}.csv")}
    skipped = {}
    for key in sorted(set(old) | set(new), key=int):
        if key not in old or key not in new:
            skipped[key] = "coded in one version only"
        elif omitted(old[key]) or omitted(new[key]):
            skipped[key] = "; ".join(filter(None, [f"v2: {omitted(old[key])}" if omitted(old[key]) else "",
                                                   f"v3: {omitted(new[key])}" if omitted(new[key]) else ""]))
    keep = [k for k in sorted(set(old) & set(new), key=int) if k not in skipped]
    result = {}
    for version, rows in (("v2", old), ("v3", new)):
        raw = out / f"{run}_{version}.csv"
        fieldnames = list(next(iter(rows.values())).keys())
        with raw.open("w", newline="", encoding=study.ENCODING) as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows[k] for k in keep)
        ruled = out / f"{run}_{version}_rules.csv"
        subprocess.run([sys.executable, str(RULES_SCRIPT), str(raw), "--output", str(ruled)], check=True,
                       stdout=subprocess.DEVNULL)
        result[version] = {"raw": {r["sheet_row"]: r for r in study.read_csv(raw)},
                           "rules": {r["sheet_row"]: r for r in study.read_csv(ruled)}}
    return result, keep, skipped


def scores(rows: dict, gold: dict, keys: list[str]) -> dict:
    per_policy_exact, per_policy_overlap = [], []
    fields = {}
    for field in CORE + EXTRA:
        ok = [exact(field, gold[k][field], rows[k][field]) for k in keys]
        fields[field] = {"exact": mean(ok)}
        if field in MULTI:
            fields[field]["jaccard"] = mean(overlap(field, gold[k][field], rows[k][field]) for k in keys)
    for k in keys:
        per_policy_exact.append(mean(exact(f, gold[k][f], rows[k][f]) for f in CORE))
        per_policy_overlap.append(mean(overlap(f, gold[k][f], rows[k][f]) for f in CORE))
    demand_pred = [single_label(rows[k]["Value_chain_focus"]) == "demand" for k in keys]
    demand_gold = [single_label(gold[k]["Value_chain_focus"]) == "demand" for k in keys]
    tp = sum(p and g for p, g in zip(demand_pred, demand_gold))
    precision = tp / sum(demand_pred) if sum(demand_pred) else float("nan")
    recall = tp / sum(demand_gold) if sum(demand_gold) else float("nan")
    f1 = 2 * precision * recall / (precision + recall) if precision and recall and precision + recall else float("nan")
    return {
        "n": len(keys), "exact": per_policy_exact, "overlap": per_policy_overlap, "fields": fields,
        "demand": {"gold": sum(demand_gold), "predicted": sum(demand_pred), "precision": precision,
                   "recall": recall, "f1": f1},
        "types_per_policy": mean(len(label_set(rows[k]["Instrument_type"])) for k in keys),
        "types_per_policy_gold": mean(len(label_set(gold[k]["Instrument_type"])) for k in keys),
    }


def pct(value) -> str:
    return "–" if value != value else f"{value:.0%}"


def pp(value) -> str:
    return "–" if value != value else f"{value * 100:+.1f} pp"


def main(argv: list[str] | None = None) -> None:
    global OLD_DIR, NEW_DIR
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--old-dir", type=Path, default=OLD_DIR, help="Runs with prompt v2")
    parser.add_argument("--new-dir", type=Path, default=NEW_DIR, help="Runs with prompt v3")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)
    OLD_DIR, NEW_DIR = args.old_dir, args.new_dir
    out = args.output_dir or NEW_DIR / "comparison"
    out.mkdir(parents=True, exist_ok=True)

    runs = [r for r in study.RUNS if (OLD_DIR / f"{r}.csv").exists() and (NEW_DIR / f"{r}.csv").exists()]
    if not runs:
        raise SystemExit(f"No run exists in both {OLD_DIR} and {NEW_DIR}. Code at least one run with --prompt v3.")
    gold = {r["sheet_row"]: r for r in study.read_csv(study.GOLD)}
    split = {r["sheet_row"]: r["split"] for r in study.read_csv(study.SPLIT_FILE)}

    lines = ["# Updated codebook (v3) vs. original codebook (v2)", "",
             f"- Run: {date.today().isoformat()}; model, examples, RAG and token budget as in the study, "
             "only the codebook/prompt differs",
             "- Core mean: average over Policy_scope, Value_chain_focus, Instrument_broad, Broad_method, "
             "Specific_method, Instrument_type. *Exact*: the whole label set must match. *Jaccard*: partial overlap "
             "for the three multi-label fields.",
             "- Test is the independent result (prompt v2 was written from train errors).", ""]
    table, disagreements = [], []
    for run in runs:
        name = study.RUNS[run][0]
        data, keep, skipped = prepare(run, out)
        lines += [f"## {name}", "", f"- Policies scored: {len(keep)}"
                  + (f"; left out: {len(skipped)} ({', '.join(f'row {k}: {v}' for k, v in list(skipped.items())[:8])}"
                     + (" …" if len(skipped) > 8 else "") + ")" if skipped else ""), ""]
        for variant in ("raw", "rules"):
            lines += [f"### {'With the R1/R2 rules' if variant == 'rules' else 'Raw model output'}", "",
                      "| Split | n | Exact v2 | Exact v3 | Change (95% CI) | Jaccard v2 | Jaccard v3 | Change (95% CI) |",
                      "|---|---|---|---|---|---|---|---|"]
            for part in SPLITS:
                keys = [k for k in keep if part == "all" or split.get(k) == part]
                if not keys:
                    continue
                s2 = scores(data["v2"][variant], gold, keys)
                s3 = scores(data["v3"][variant], gold, keys)
                cells = [part, str(len(keys))]
                for metric in ("exact", "overlap"):
                    diff = [b - a for a, b in zip(s2[metric], s3[metric])]
                    lo, hi = bootstrap(diff)
                    star = " *" if lo > 0 or hi < 0 else ""
                    cells += [pct(mean(s2[metric])), pct(mean(s3[metric])),
                              f"{pp(mean(diff))}{star} ({pp(lo)} to {pp(hi)})"]
                    table.append({"run": name, "variant": variant, "split": part, "metric": metric, "n": len(keys),
                                  "v2": mean(s2[metric]), "v3": mean(s3[metric]), "change": mean(diff),
                                  "ci_low": lo, "ci_high": hi})
                lines.append("| " + " | ".join(cells) + " |")
            lines += ["", "\\* the 95% interval of the change does not include 0.", ""]

            keys = [k for k in keep if split.get(k) == "test"] or keep
            label = "test" if any(split.get(k) == "test" for k in keep) else "all"
            s2 = scores(data["v2"][variant], gold, keys)
            s3 = scores(data["v3"][variant], gold, keys)
            lines += [f"Per field ({label}, n={len(keys)}):", "",
                      "| Field | v2 | v3 | Fixed | Broken |", "|---|---|---|---|---|"]
            for field in CORE + EXTRA:
                a = [exact(field, gold[k][field], data["v2"][variant][k][field]) for k in keys]
                b = [exact(field, gold[k][field], data["v3"][variant][k][field]) for k in keys]
                fixed = sum(x < y for x, y in zip(a, b))
                broken = sum(x > y for x, y in zip(a, b))
                extra = ""
                if field in MULTI:
                    extra = (f" (Jaccard {s2['fields'][field]['jaccard']:.2f} → {s3['fields'][field]['jaccard']:.2f})")
                bold = f"**{field}**" if field in CORE else field
                lines.append(f"| {bold} | {pct(mean(a))} | {pct(mean(b))}{extra} | {fixed} | {broken} |")
            d2, d3 = s2["demand"], s3["demand"]
            lines += ["", f"Focus ({label}): Demand and instrument types", "",
                      "| | v2 | v3 |", "|---|---|---|",
                      f"| Demand: expert-coded / predicted | {d2['gold']} / {d2['predicted']} | {d3['gold']} / {d3['predicted']} |",
                      f"| Demand precision | {pct(d2['precision'])} | {pct(d3['precision'])} |",
                      f"| Demand recall | {pct(d2['recall'])} | {pct(d3['recall'])} |",
                      f"| Demand F1 | {pct(d2['f1'])} | {pct(d3['f1'])} |",
                      f"| Instrument_type exact | {pct(s2['fields']['Instrument_type']['exact'])} | "
                      f"{pct(s3['fields']['Instrument_type']['exact'])} |",
                      f"| Instrument_type Jaccard | {s2['fields']['Instrument_type']['jaccard']:.2f} | "
                      f"{s3['fields']['Instrument_type']['jaccard']:.2f} |",
                      f"| Instrument types per policy (experts: {s2['types_per_policy_gold']:.1f}) | "
                      f"{s2['types_per_policy']:.1f} | {s3['types_per_policy']:.1f} |", ""]

        for k in keep:
            for field in CORE + EXTRA:
                a, b = data["v2"]["raw"][k][field], data["v3"]["raw"][k][field]
                if exact(field, a, b) < 1:
                    disagreements.append({
                        "run": name, "sheet_row": k, "split": split.get(k, ""),
                        "Jurisdiction": gold[k].get("Jurisdiction", ""),
                        "Document_full_title": gold[k].get("Document_full_title", ""), "field": field,
                        "expert": gold[k][field], "v2": a, "v3": b,
                        "v3_matches_expert": "yes" if exact(field, gold[k][field], b) == 1 else "no"})

    lines += ["## How to read this", "",
              "- The expert coding (gold standard) follows the original codebook. Where v3 changes a convention on "
              "purpose (explicit CDR targets → Demand, no title-based coding of NDCs), a lower score can mean the "
              "gold standard still follows the old rule. `disagreements.csv` lists every field where v2 and v3 "
              "differ, for expert review.",
              "- The R1/R2 rules (NDC → Framework/Regulatory/Cross-cutting/target; Framework → target/Other) code "
              "by title, which the v3 codebook advises against; the raw results are the fair test of v3.",
              "- With about 30 test policies, only large changes are distinguishable from noise."]
    (out / "codebook_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for path, rows in ((out / "codebook_comparison.csv", table), (out / "disagreements.csv", disagreements)):
        with path.open("w", newline="", encoding=study.ENCODING) as handle:
            if rows:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    print("\n".join(lines))
    print(f"\nWrote {out}/")


if __name__ == "__main__":
    main()
