#!/usr/bin/env python3
"""Broad_method and Specific_method accuracy by CDR policy category.

Uses the 31 categories in src/scripts/cdr-categories (one type per gold-standard
policy, in five groups) and the same exact-match definition as the geography
analysis. Default input is the 6,000-token run (76 policies).

Outputs, in --out:
    group_accuracy.csv, category_accuracy.csv, variance.csv
    group_accuracy.png, category_accuracy.png, variance_shares.png
    policy_types.md, summary.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src" / "scripts" / "cdr-categories"))

import analysis as geo  # noqa: E402
from categories import CATEGORIES, GROUPS, row_category  # noqa: E402

GROUP_ORDER = ["A", "B", "C", "D", "E"]
SHORT = {
    "A": "Targets and\nstrategies",
    "B": "Financial\nmeasures",
    "C": "Carbon\nmarkets",
    "D": "Regulation and\nsafeguards",
    "E": "Measurement and\ninformation",
}
PRED = REPO / "results" / "rag-few-shot-study" / "benchmark" / "predictions"
OUT = REPO / "results" / "rag-few-shot-study" / "benchmark" / "policy-types"


def attach_categories(frame: pd.DataFrame) -> pd.DataFrame:
    cat = row_category()
    missing = sorted(set(frame["sheet_row"]) - set(cat))
    if missing:
        raise SystemExit(f"No CDR category for rows: {', '.join(missing)}")
    out = frame.copy()
    out["category_number"] = out["sheet_row"].map(lambda row: cat[row][0])
    out["group"] = out["sheet_row"].map(lambda row: cat[row][1])
    out["category_name"] = out["sheet_row"].map(lambda row: cat[row][2])
    out["group_name"] = out["group"].map(GROUPS)
    return out


def as_geo(frame: pd.DataFrame) -> pd.DataFrame:
    """Group plays the role of continent, category the role of country."""
    out = frame.copy()
    out["continent"] = out["group"]
    out["Jurisdiction"] = out["category_name"]
    return out


def ordered(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    frame = frame.copy()
    frame[column] = pd.Categorical(frame[column], GROUP_ORDER, ordered=True)
    return frame.sort_values([column, "category_number"] if "category_number" in frame.columns else [column])


def plot_groups(group_df: pd.DataFrame, overall: dict, path: Path, note: str) -> None:
    present = [g for g in GROUP_ORDER if g in set(group_df["group"])]
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=200, sharey=True)
    fig.patch.set_facecolor(geo.SURFACE)
    x = np.arange(len(present))
    width = 0.36
    metrics = [("accuracy", "Exact-match accuracy", "ci_low", "ci_high"),
               ("jaccard", "Mean Jaccard overlap", None, None)]
    for ax, (col, title, lo, hi) in zip(axes, metrics):
        for i, field in enumerate(geo.FIELDS):
            part = group_df[group_df.field == field].set_index("group").loc[present]
            offset = (i - 0.5) * (width + 0.05)
            values = part[col].to_numpy()
            ax.bar(x + offset, values, width=width, color=geo.FIELD_COLOR[field],
                   label=field.replace("_", " "), zorder=2)
            if lo:
                low = values - part[lo].to_numpy()
                high = part[hi].to_numpy() - values
                ax.errorbar(x + offset, values, yerr=np.vstack([low, high]), fmt="none",
                            ecolor=geo.TEXT, elinewidth=0.7, capsize=2.5, zorder=3)
            ax.axhline(overall[field][col], color=geo.FIELD_COLOR[field], ls="--", lw=0.8, zorder=1)
        ax.set_xticks(x)
        labels = []
        for g in present:
            n = int(group_df[(group_df.group == g) & (group_df.field == geo.FIELDS[0])]["n"].iloc[0])
            labels.append(f"{SHORT[g]}\n(n={n})")
        ax.set_xticklabels(labels, fontsize=8, color=geo.TEXT)
        ax.set_ylim(0, 1.08)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.set_title(title, loc="left", fontsize=10, color=geo.TEXT, pad=8)
        geo.style(ax)
        ax.set_ylabel("Agreement with expert coding" if ax is axes[0] else "", fontsize=8, color=geo.MUTED)
    axes[0].legend(frameon=False, fontsize=8, labelcolor=geo.TEXT, loc="upper right")
    fig.suptitle("Broad method and specific method by policy group", fontsize=12, color=geo.TEXT, x=0.02, ha="left")
    fig.text(0.02, 0.01, note, fontsize=7.5, color=geo.MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(path, facecolor=geo.SURFACE)
    plt.close(fig)


def plot_categories(category_df: pd.DataFrame, path: Path, note: str) -> None:
    base = category_df[category_df.field == geo.FIELDS[0]].sort_values(["group", "category_number"])
    names = base["category_name"].tolist()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, max(4.8, 0.42 * len(names) + 1.5)), dpi=200, sharey=True)
    fig.patch.set_facecolor(geo.SURFACE)
    y = np.arange(len(names))
    spans, start = [], 0
    for g in GROUP_ORDER:
        n = int((base["group"] == g).sum())
        if n:
            spans.append((g, start, start + n - 1))
            start += n
    for ax, field, title in zip(axes, geo.FIELDS, ["Broad method", "Specific method"]):
        part = category_df[category_df.field == field].set_index("category_name").loc[names]
        for i, (_, y0, y1) in enumerate(spans):
            ax.axhspan(y0 - 0.5, y1 + 0.5, color="#f3f2ee" if i % 2 == 0 else "#e7e6e1", zorder=0)
        acc = part["accuracy"].to_numpy()
        ax.errorbar(acc, y, xerr=np.vstack([acc - part["ci_low"].to_numpy(), part["ci_high"].to_numpy() - acc]),
                    fmt="o", color=geo.FIELD_COLOR[field], ecolor=geo.MUTED, elinewidth=0.8, capsize=2, ms=5, zorder=2)
        ax.axvline(float(part["accuracy"].mul(part["n"]).sum() / part["n"].sum()), color=geo.FIELD_COLOR[field], ls="--", lw=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{name}  (n={int(part.loc[name, 'n'])})" for name in names], fontsize=8, color=geo.TEXT)
        ax.set_xlim(-0.02, 1.02)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.set_xlabel("Exact-match accuracy", fontsize=8, color=geo.MUTED)
        ax.set_title(title, loc="left", fontsize=10, color=geo.TEXT, pad=8)
        geo.style(ax)
        ax.grid(axis="x", color=geo.GRID, linewidth=0.8)
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    fig.suptitle("Exact-match accuracy by policy category", fontsize=12, color=geo.TEXT, x=0.02, ha="left")
    fig.text(0.02, 0.005, note, fontsize=7.5, color=geo.MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(path, facecolor=geo.SURFACE)
    plt.close(fig)


def plot_variance(rows: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 3.8), dpi=200)
    fig.patch.set_facecolor(geo.SURFACE)
    labels = ["Between\ngroups", "Between categories\nwithin a group", "Within those\ncategories", "One policy\nin the category"]
    keys = ["ss_continent", "ss_repeat_country", "ss_within_country", "ss_single_policy"]
    colors = [geo.BLUE, geo.GREEN, geo.AMBER, geo.GRAY]
    y = np.arange(len(rows))
    left = np.zeros(len(rows))
    for key, color, label in zip(keys, colors, labels):
        vals = np.array([r[key] / r["ss_total"] if r["ss_total"] else 0 for r in rows])
        ax.barh(y, vals, left=left, color=color, height=0.55, label=label, zorder=2)
        for i, (v, start) in enumerate(zip(vals, left)):
            if v >= 0.08:
                ax.text(start + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if key != "ss_single_policy" else geo.TEXT)
        left += vals
    ax.set_yticks(y)
    ax.set_yticklabels([r["field"].replace("_", " ") for r in rows], fontsize=9, color=geo.TEXT)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of variation in correct / incorrect", fontsize=8, color=geo.MUTED)
    ax.set_title("Where the exact-match differences sit", loc="left", fontsize=11, color=geo.TEXT, pad=8)
    geo.style(ax)
    ax.grid(axis="x", color=geo.GRID, linewidth=0.8)
    ax.legend(frameon=False, fontsize=7.5, labelcolor=geo.TEXT, ncol=2, loc="upper center",
              bbox_to_anchor=(0.5, -0.22), borderaxespad=0)
    fig.tight_layout()
    fig.savefig(path, facecolor=geo.SURFACE, bbox_inches="tight")
    plt.close(fig)


def write_report(summary: dict, path: Path) -> None:
    b, s = summary["fields"]["Broad_method"], summary["fields"]["Specific_method"]
    lines = [
        "# Policy types and the weak method fields",
        "",
        "Question: do Broad_method and Specific_method miss more in some CDR policy types than in others?",
        "",
        f"- Run: **{summary['run_label']}**. Scored policies: **{summary['n_policies']}** "
        f"({summary['n_test']} test, {summary['n_train']} train).",
        "- Types: the 31 CDR policy categories in `src/scripts/cdr-categories/categories.py`, one category per policy, "
        "in five groups. Assigned from the title, the expert CDR link and the expert coding, not from the model output.",
        "- Accuracy is exact agreement of the whole label set. Jaccard is partial overlap.",
        "- Primary numbers are the RAG + few-shot run, raw output. Rules do not change either method field.",
        "",
        "## Answer",
        "",
        summary["answer"],
        "",
        "## Accuracy by group, RAG + few-shot",
        "",
        "| Group | Policies | Broad method | 95% CI | Jaccard | Specific method | 95% CI | Jaccard |",
        "|---|---|---|---|---|---|---|---|",
    ]
    broad = {r["group"]: r for r in b["groups"]}
    spec = {r["group"]: r for r in s["groups"]}
    for g in GROUP_ORDER:
        if g not in broad:
            continue
        br, sp = broad[g], spec[g]
        lines.append(
            f"| {g}. {GROUPS[g]} | {br['n']} | {geo.pct(br['accuracy'])} ({br['k_exact']}/{br['n']}) | "
            f"{geo.pct(br['ci_low'])}–{geo.pct(br['ci_high'])} | {br['jaccard']:.2f} | "
            f"{geo.pct(sp['accuracy'])} ({sp['k_exact']}/{sp['n']}) | "
            f"{geo.pct(sp['ci_low'])}–{geo.pct(sp['ci_high'])} | {sp['jaccard']:.2f} |"
        )
    lines += [
        "",
        f"Overall: Broad method {geo.pct(b['accuracy'])} ({b['k_exact']}/{b['n']}), Jaccard {b['jaccard']:.2f}. "
        f"Specific method {geo.pct(s['accuracy'])} ({s['k_exact']}/{s['n']}), Jaccard {s['jaccard']:.2f}.",
        "",
        "## Does policy type beat chance?",
        "",
        "The statistic is the share of variation in the correct/incorrect outcome that sits between the five groups, "
        f"and between categories inside a group. Permutation test, {geo.DRAWS:,} shuffles, seed {geo.SEED}.",
        "",
        "| Field | Between groups | 95th pct of shuffles | Permutation p | Between categories within groups | Category test |",
        "|---|---|---|---|---|---|",
    ]
    for field, row in (("Broad method", b), ("Specific method", s)):
        category_p = "not identified" if row["p_country_within"] is None else f"{row['p_country_within']:.2f}"
        lines.append(
            f"| {field} | {row['eta_continent']:.0%} | {row['null95_continent']:.0%} | {row['p_continent']:.2f} | "
            f"{row['eta_country_within']:.0%} | {category_p} |"
        )
    lines += [
        "",
        "## Categories with at least two policies",
        "",
        "| Group | Category | Policies | Broad method | Specific method | Expert Conventional CDR | Expert Multiple |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in summary["categories"]:
        if row["n"] < 2:
            continue
        lines.append(
            f"| {row['group']}. {GROUPS[row['group']]} | {row['category_name']} | {row['n']} | "
            f"{row['broad_k']}/{row['n']} ({geo.pct(row['broad'])}) | {row['spec_k']}/{row['n']} ({geo.pct(row['spec'])}) | "
            f"{row['conventional']}/{row['n']} | {row['multiple']}/{row['n']} |"
        )
    lines += [
        "",
        f"Among categories with two or more policies, the share of Broad-method variation that sits between categories is "
        f"{b['eta_repeat_countries']:.0%} (permutation p {b['p_repeat_countries']:.2f}). "
        f"For Specific method: {s['eta_repeat_countries']:.0%} (p {s['p_repeat_countries']:.2f}).",
        "",
        "## One row per source document",
        "",
        f"Shared documents collapsed from {summary['n_policies']} policy rows to {summary['documents']['n_documents']} documents.",
        "",
        "| Field | Between groups | Permutation p |",
        "|---|---|---|",
    ]
    for field in geo.FIELDS:
        row = summary["documents"]["fields"][field]
        lines.append(f"| {field.replace('_', ' ')} | {row['eta_continent']:.0%} | {row['p_continent']:.2f} |")
    lines += ["", "## Test policies only", "",
              "| Field | Policies | Exact match | Between groups | Permutation p |",
              "|---|---|---|---|---|"]
    for field in geo.FIELDS:
        row = summary["test_only"][field]
        lines.append(
            f"| {field.replace('_', ' ')} | {row['n']} | {geo.pct(row['accuracy'])} | "
            f"{row['eta_continent']:.0%} | {row['p_continent']:.2f} |"
        )
    single = [row for row in summary["categories"] if row["n"] == 1]
    if single:
        lines += ["", "## Categories with one scored policy", "",
                  "| Group | Category | Broad method | Specific method |",
                  "|---|---|---|---|"]
        for row in single:
            lines.append(
                f"| {row['group']} | {row['category_name']} | {row['broad_k']}/1 | {row['spec_k']}/1 |"
            )
    lines += [
        "",
        "## How to read this",
        "",
        "- Targets and strategies hold most of the 76 policies, and NDCs hold most of that group. The other four groups are a handful of policies each, so their bars have wide intervals.",
        "- A category was assigned from the expert sheet. The accuracy is still the model's method labels against those experts, so the comparison is which policy types the model codes correctly.",
        "- Conventional CDR was exact on every policy in the geography analysis of this run. A category that is mostly Conventional CDR will look accurate for that reason.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, default=PRED)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--label", default="rag-few-shot-study, 6,000-token run")
    args = parser.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    data = attach_categories(geo.load_policies(args.predictions))
    primary = data[data.run == geo.RUNS[geo.PRIMARY]].copy()
    methods = primary[primary.field.isin(geo.FIELDS)].copy()
    one = methods[methods.field == geo.FIELDS[0]]
    n_policies = int(one["sheet_row"].nunique())

    group_rows, category_rows = [], []
    for field in geo.FIELDS:
        part = methods[methods.field == field]
        g = geo.group_accuracy(part, ["group"])
        g.insert(0, "field", field)
        group_rows.append(g)
        c = geo.group_accuracy(part, ["group", "category_number", "category_name"])
        c.insert(0, "field", field)
        category_rows.append(c)
    group_df = ordered(pd.concat(group_rows, ignore_index=True), "group")
    category_df = pd.concat(category_rows, ignore_index=True)
    category_df["group"] = pd.Categorical(category_df["group"], GROUP_ORDER, ordered=True)
    category_df = category_df.sort_values(["group", "category_number", "field"])

    field_stats, variance_rows = {}, []
    for i, field in enumerate(geo.FIELDS):
        part = as_geo(methods[methods.field == field].sort_values("sheet_row"))
        stats = geo.tests_for(part, geo.SEED + 300 + i * 10)
        stats["field"] = field
        stats["n"] = int(len(part))
        stats["k_exact"] = int(part["exact"].sum())
        stats["accuracy"] = float(part["exact"].mean())
        stats["jaccard"] = float(part["jaccard"].mean())
        stats["groups"] = group_df[group_df.field == field].to_dict("records")
        field_stats[field] = stats
        variance_rows.append(stats)

    broad = methods[methods.field == "Broad_method"]
    categories = []
    for (group, number, name), g in broad.groupby(["group", "category_number", "category_name"], sort=False):
        spec = methods[(methods.field == "Specific_method") & (methods.category_name == name)]
        categories.append({
            "group": str(group),
            "category_number": int(number),
            "category_name": name,
            "n": int(len(g)),
            "broad": float(g["exact"].mean()),
            "broad_k": int(g["exact"].sum()),
            "spec": float(spec["exact"].mean()),
            "spec_k": int(spec["exact"].sum()),
            "conventional": int(g["gold"].eq("Conventional CDR").sum()),
            "multiple": int(g["gold"].eq("Multiple").sum()),
        })
    categories.sort(key=lambda row: (GROUP_ORDER.index(row["group"]), row["category_number"]))

    documents = {"n_documents": None, "fields": {}}
    for i, field in enumerate(geo.FIELDS):
        part = methods[methods.field == field]
        collapsed = geo.document_rows(part.assign(continent=part["group"]))
        documents["n_documents"] = int(len(collapsed))
        documents["fields"][field] = geo.continent_on_units(
            collapsed["exact"].to_numpy(dtype=float), collapsed["continent"].to_numpy(), geo.SEED + 400 + i * 10,
        )

    test_only = {}
    test_methods = methods[methods["split"] == "test"]
    for i, field in enumerate(geo.FIELDS):
        part = as_geo(test_methods[test_methods.field == field].sort_values("sheet_row"))
        stats = geo.tests_for(part, geo.SEED + 500 + i * 10)
        test_only[field] = {
            "n": int(len(part)),
            "accuracy": float(part["exact"].mean()) if len(part) else float("nan"),
            "eta_continent": stats["eta_continent"],
            "p_continent": stats["p_continent"],
        }

    bits = []
    for field, label in (("Broad_method", "Broad method"), ("Specific_method", "Specific method")):
        st = field_stats[field]
        if st["p_continent"] < 0.05:
            bits.append(
                f"{label} differs by policy group (between-group share {st['eta_continent']:.0%}, "
                f"permutation p {st['p_continent']:.2f})."
            )
        else:
            bits.append(
                f"{label} does not differ by the five policy groups beyond chance "
                f"(between-group share {st['eta_continent']:.0%}, permutation p {st['p_continent']:.2f})."
            )
    if all(field_stats[f]["p_country_within"] is not None and field_stats[f]["p_country_within"] < 0.05 for f in geo.FIELDS):
        bits.append("Categories inside a group differ beyond chance on both fields.")
    elif any(field_stats[f]["p_country_within"] is not None and field_stats[f]["p_country_within"] < 0.05 for f in geo.FIELDS):
        which = [f.replace("_", " ") for f in geo.FIELDS
                 if field_stats[f]["p_country_within"] is not None and field_stats[f]["p_country_within"] < 0.05]
        bits.append("Categories inside a group differ beyond chance on " + " and ".join(which) + ".")
    else:
        bits.append("Categories inside a group do not differ beyond chance on either field.")
    answer = " ".join(bits)

    def records(rows):
        cleaned = []
        for row in rows:
            cleaned.append({
                key: (str(value) if key in {"group", "continent"} else
                      float(value) if isinstance(value, (float, np.floating)) else
                      int(value) if isinstance(value, (int, np.integer)) else value)
                for key, value in row.items()
            })
        return cleaned

    summary = {
        "run_label": args.label,
        "n_policies": n_policies,
        "n_test": int((one["split"] == "test").sum()),
        "n_train": int((one["split"] == "train").sum()),
        "answer": answer,
        "fields": {
            field: {k: v for k, v in field_stats[field].items() if k != "groups"} | {"groups": records(field_stats[field]["groups"])}
            for field in geo.FIELDS
        },
        "categories": categories,
        "documents": documents,
        "test_only": test_only,
    }

    def convert(obj):
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, dict):
            return {str(k): convert(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert(v) for v in obj]
        return obj

    summary = convert(summary)
    group_df.to_csv(out / "group_accuracy.csv", index=False)
    category_df.to_csv(out / "category_accuracy.csv", index=False)
    pd.DataFrame([{
        "field": r["field"], "eta_group": r["eta_continent"], "p_group": r["p_continent"],
        "eta_category_within": r["eta_country_within"], "p_category_within": r["p_country_within"],
        "eta_repeat_categories": r.get("eta_repeat_countries"), "p_repeat_categories": r.get("p_repeat_countries"),
    } for r in variance_rows]).to_csv(out / "variance.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    write_report(summary, out / "policy_types.md")
    note = (f"RAG + few-shot, raw output, {n_policies} policies ({args.label}). "
            "Dashed lines: overall accuracy. Whiskers: 95% Wilson interval. "
            "Groups from the CDR policy categories.")
    overall = {field: {"accuracy": field_stats[field]["accuracy"], "jaccard": field_stats[field]["jaccard"]} for field in geo.FIELDS}
    plot_groups(group_df, overall, out / "group_accuracy.png", note)
    shown = category_df[category_df.n >= 2]
    plot_categories(shown, out / "category_accuracy.png",
                    "RAG + few-shot, raw output. Categories with at least two policies. "
                    "Whiskers: 95% Wilson interval. Dashed line: overall accuracy. Bands are the five groups.")
    plot_variance(variance_rows, out / "variance_shares.png")
    print(answer)
    print(group_df.to_string(index=False))
    print(pd.DataFrame(categories).to_string(index=False))
    print("documents", json.dumps(documents, default=float))
    print("test", json.dumps(test_only, default=float))
    # silence unused import if CATEGORIES is only documentation
    assert len(CATEGORIES) == 31


if __name__ == "__main__":
    main()
