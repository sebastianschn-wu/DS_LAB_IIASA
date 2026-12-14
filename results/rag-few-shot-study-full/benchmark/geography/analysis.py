#!/usr/bin/env python3
"""Where Broad_method and Specific_method accuracy sits: continent or country.

Scores the 24 policies shared by the three rag-few-shot-study-full runs against the
expert coding, with the same exact-match and Jaccard definitions as the benchmark.
Continents follow the UN M49 geoscheme (Russia in Europe, Turkey in Asia, the
European Union in Europe).

Outputs, next to this file:
    continent_accuracy.csv, country_accuracy.csv, variance.csv, policy_scores.csv
    continent_accuracy.png, country_accuracy.png, variance_shares.png
    summary.json, geography.md
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "src" / "scripts" / "benchmark"))

from metrics import jaccard, label_set  # noqa: E402

OUT = Path(__file__).resolve().parent
GOLD = REPO / "data" / "processed" / "gold_standard_clean.csv"
SPLIT = REPO / "src" / "resources" / "train_test_split.csv"
PRED = REPO / "results" / "rag-few-shot-study-full" / "benchmark" / "predictions"
FIELDS = ["Broad_method", "Specific_method"]
CORE = [
    "Policy_scope",
    "Value_chain_focus",
    "Instrument_broad",
    "Broad_method",
    "Specific_method",
    "Instrument_type",
]
RUNS = {
    "combined": "RAG + few-shot",
    "rag_only": "RAG only",
    "few_shot_only": "few-shot only",
}
PRIMARY = "combined"
DRAWS = 10_000
SEED = 42

# UN M49 continental regions. Russia is Eastern Europe; Turkey is Western Asia.
CONTINENT = {
    "DZA": "Africa", "AGO": "Africa", "BEN": "Africa", "BWA": "Africa", "BFA": "Africa",
    "BDI": "Africa", "CPV": "Africa", "CMR": "Africa", "CAF": "Africa", "TCD": "Africa",
    "COM": "Africa", "COG": "Africa", "COD": "Africa", "CIV": "Africa", "DJI": "Africa",
    "EGY": "Africa", "GNQ": "Africa", "ERI": "Africa", "SWZ": "Africa", "ETH": "Africa",
    "GAB": "Africa", "GMB": "Africa", "GHA": "Africa", "GIN": "Africa", "GNB": "Africa",
    "KEN": "Africa", "LSO": "Africa", "LBR": "Africa", "LBY": "Africa", "MDG": "Africa",
    "MWI": "Africa", "MLI": "Africa", "MRT": "Africa", "MUS": "Africa", "MAR": "Africa",
    "MOZ": "Africa", "NAM": "Africa", "NER": "Africa", "NGA": "Africa", "RWA": "Africa",
    "STP": "Africa", "SEN": "Africa", "SYC": "Africa", "SLE": "Africa", "SOM": "Africa",
    "ZAF": "Africa", "SSD": "Africa", "SDN": "Africa", "TZA": "Africa", "TGO": "Africa",
    "TUN": "Africa", "UGA": "Africa", "ZMB": "Africa", "ZWE": "Africa",
    "AFG": "Asia", "ARM": "Asia", "AZE": "Asia", "BHR": "Asia", "BGD": "Asia", "BTN": "Asia",
    "BRN": "Asia", "KHM": "Asia", "CHN": "Asia", "CYP": "Asia", "GEO": "Asia", "IND": "Asia",
    "IDN": "Asia", "IRN": "Asia", "IRQ": "Asia", "ISR": "Asia", "JPN": "Asia", "JOR": "Asia",
    "KAZ": "Asia", "KWT": "Asia", "KGZ": "Asia", "LAO": "Asia", "LBN": "Asia", "MYS": "Asia",
    "MDV": "Asia", "MNG": "Asia", "MMR": "Asia", "NPL": "Asia", "PRK": "Asia", "OMN": "Asia",
    "PAK": "Asia", "PHL": "Asia", "QAT": "Asia", "SAU": "Asia", "SGP": "Asia", "KOR": "Asia",
    "LKA": "Asia", "SYR": "Asia", "TWN": "Asia", "TJK": "Asia", "THA": "Asia", "TLS": "Asia",
    "TUR": "Asia", "TKM": "Asia", "ARE": "Asia", "UZB": "Asia", "VNM": "Asia", "YEM": "Asia",
    "ALB": "Europe", "AND": "Europe", "AUT": "Europe", "BLR": "Europe", "BEL": "Europe",
    "BIH": "Europe", "BGR": "Europe", "HRV": "Europe", "CZE": "Europe", "DNK": "Europe",
    "EST": "Europe", "FIN": "Europe", "FRA": "Europe", "DEU": "Europe", "GRC": "Europe",
    "HUN": "Europe", "ISL": "Europe", "IRL": "Europe", "ITA": "Europe", "LVA": "Europe",
    "LIE": "Europe", "LTU": "Europe", "LUX": "Europe", "MLT": "Europe", "MDA": "Europe",
    "MCO": "Europe", "MNE": "Europe", "NLD": "Europe", "MKD": "Europe", "NOR": "Europe",
    "POL": "Europe", "PRT": "Europe", "ROU": "Europe", "RUS": "Europe", "SMR": "Europe",
    "SRB": "Europe", "SVK": "Europe", "SVN": "Europe", "ESP": "Europe", "SWE": "Europe",
    "CHE": "Europe", "UKR": "Europe", "GBR": "Europe", "VAT": "Europe", "EU": "Europe",
    "CAN": "North America", "USA": "North America", "MEX": "North America",
    "GTM": "North America", "BLZ": "North America", "CRI": "North America", "SLV": "North America",
    "HND": "North America", "NIC": "North America", "PAN": "North America",
    "ARG": "South America", "BOL": "South America", "BRA": "South America", "CHL": "South America",
    "COL": "South America", "ECU": "South America", "GUY": "South America", "PRY": "South America",
    "PER": "South America", "SUR": "South America", "URY": "South America", "VEN": "South America",
    "AUS": "Oceania", "NZL": "Oceania", "FJI": "Oceania", "PNG": "Oceania",
}
CONTINENT_ORDER = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]

SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
GREEN = "#1baf7a"
AMBER = "#eda100"
GRAY = "#c5c4bf"
FIELD_COLOR = {"Broad_method": BLUE, "Specific_method": ORANGE}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    z2 = z * z
    den = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / den
    margin = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / den
    return max(0.0, centre - margin), min(1.0, centre + margin)


def ss_between(y: np.ndarray, groups: np.ndarray) -> tuple[float, float]:
    grand = float(y.mean())
    total = float(np.sum((y - grand) ** 2))
    between = 0.0
    for g in pd.unique(groups):
        part = y[groups == g]
        between += float(len(part)) * (float(part.mean()) - grand) ** 2
    return between, total


def ss_nested(y: np.ndarray, continent: np.ndarray, country: np.ndarray) -> float:
    """Sum of squares of country means around their continent mean."""
    ss = 0.0
    for c in pd.unique(continent):
        mask = continent == c
        yc, cc = y[mask], country[mask]
        mu = float(yc.mean())
        for k in pd.unique(cc):
            part = yc[cc == k]
            ss += float(len(part)) * (float(part.mean()) - mu) ** 2
    return ss


def permutation_p(observed: float, draw, draws: int, seed: int) -> tuple[float, float, bool]:
    """One-sided p for a larger-than-chance statistic. Returns p, null 95th pct, invariant."""
    rng = np.random.default_rng(seed)
    null = np.empty(draws)
    for i in range(draws):
        null[i] = draw(rng)
    invariant = bool(np.allclose(null, observed))
    p = (1 + int(np.sum(null >= observed - 1e-12))) / (1 + draws)
    return p, float(np.quantile(null, 0.95)), invariant


def load_policies(pred_dir: Path) -> pd.DataFrame:
    gold = pd.read_csv(GOLD, dtype=str, encoding="utf-8-sig").fillna("")
    gold["sheet_row"] = gold["sheet_row"].str.strip()
    keep = ["sheet_row", "Jurisdiction", "Iso", "Document_full_title", "shared_document_group"]
    keep += [f for f in CORE if f not in keep]
    base = gold[keep].copy()
    unknown = sorted(set(base["Iso"]) - set(CONTINENT))
    # only the scored rows need a continent; checked after the filter
    frames = []
    for run, name in RUNS.items():
        pred = pd.read_csv(pred_dir / f"{run}.csv", dtype=str, encoding="utf-8-sig").fillna("")
        pred["sheet_row"] = pred["sheet_row"].str.strip()
        merged = pred[["sheet_row"] + CORE].merge(base, on="sheet_row", suffixes=("_pred", "_gold"))
        if len(merged) != len(pred):
            raise SystemExit(f"{run}: {len(pred) - len(merged)} predictions did not match the gold standard")
        long = []
        for field in CORE:
            sets_g = [label_set(v) for v in merged[f"{field}_gold"]]
            sets_p = [label_set(v) for v in merged[f"{field}_pred"]]
            long.append(pd.DataFrame({
                "sheet_row": merged["sheet_row"],
                "run": name,
                "field": field,
                "exact": [g == p for g, p in zip(sets_g, sets_p)],
                "jaccard": [jaccard(g, p) for g, p in zip(sets_g, sets_p)],
                "n_gold": [len(g - {"(none)"}) for g in sets_g],
                "gold": merged[f"{field}_gold"].values,
                "pred": merged[f"{field}_pred"].values,
            }))
        scored = pd.concat(long, ignore_index=True)
        meta = merged[["sheet_row", "Jurisdiction", "Iso", "Document_full_title", "shared_document_group"]]
        frames.append(scored.merge(meta, on="sheet_row"))
    out = pd.concat(frames, ignore_index=True)
    missing = sorted(set(out["Iso"]) - set(CONTINENT))
    if missing:
        raise SystemExit(f"No continent for ISO codes: {', '.join(missing)}")
    out["continent"] = out["Iso"].map(CONTINENT)
    split = pd.read_csv(SPLIT, dtype=str, encoding="utf-8-sig").fillna("")
    split["sheet_row"] = split["sheet_row"].str.strip()
    out = out.merge(split[["sheet_row", "split"]], on="sheet_row", how="left")
    out["split"] = out["split"].fillna("")
    return out


def group_accuracy(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    for values, part in df.groupby(keys, sort=False):
        if not isinstance(values, tuple):
            values = (values,)
        record = dict(zip(keys, values))
        record["n"] = int(len(part))
        record["k_exact"] = int(part["exact"].sum())
        record["accuracy"] = float(part["exact"].mean())
        lo, hi = wilson(record["k_exact"], record["n"])
        record["ci_low"], record["ci_high"] = lo, hi
        record["jaccard"] = float(part["jaccard"].mean())
        rows.append(record)
    return pd.DataFrame(rows)


def decompose(y: np.ndarray, continent: np.ndarray, country: np.ndarray, multi: np.ndarray) -> dict:
    ss_c, ss_t = ss_between(y, continent)
    ss_k = ss_nested(y, continent, country)
    ss_within = ss_t - ss_c - ss_k
    # split the within-continent country term into repeat countries and single-policy countries
    ss_repeat = ss_single = 0.0
    for c in pd.unique(continent):
        mask = continent == c
        yc, cc, mc = y[mask], country[mask], multi[mask]
        mu = float(yc.mean())
        for k in pd.unique(cc):
            part = yc[cc == k]
            piece = float(len(part)) * (float(part.mean()) - mu) ** 2
            if mc[cc == k][0]:
                ss_repeat += piece
            else:
                ss_single += piece
    return {
        "ss_total": ss_t,
        "ss_continent": ss_c,
        "ss_country": ss_k,
        "ss_within_country": ss_within,
        "ss_repeat_country": ss_repeat,
        "ss_single_policy": ss_single,
        "eta_continent": ss_c / ss_t if ss_t else float("nan"),
        "eta_country_within": ss_k / ss_t if ss_t else float("nan"),
    }


def tests_for(df: pd.DataFrame, seed: int) -> dict:
    y = df["exact"].to_numpy(dtype=float)
    continent = df["continent"].to_numpy()
    country = df["Jurisdiction"].to_numpy()
    counts = df.groupby("Jurisdiction")["sheet_row"].transform("size").to_numpy()
    multi = counts >= 2
    parts = decompose(y, continent, country, multi)
    ss_t = parts["ss_total"]

    def continent_draw(rng):
        between, total = ss_between(rng.permutation(y), continent)
        return between / total if total else 0.0

    def country_draw(rng):
        shuffled = y.copy()
        for c in pd.unique(continent):
            idx = np.flatnonzero(continent == c)
            shuffled[idx] = rng.permutation(shuffled[idx])
        return ss_nested(shuffled, continent, country) / ss_t if ss_t else 0.0

    p_cont, null95, _ = permutation_p(parts["eta_continent"], continent_draw, DRAWS, seed)
    p_cty, _, invariant = permutation_p(parts["eta_country_within"], country_draw, DRAWS, seed + 1)
    parts.update({
        "p_continent": p_cont,
        "null95_continent": null95,
        "p_country_within": None if invariant else p_cty,
        "country_test_identified": not invariant,
    })
    repeat = df[df["Jurisdiction"].isin(df.groupby("Jurisdiction")["sheet_row"].size().loc[lambda s: s >= 2].index)]
    parts["n_repeat_policies"] = int(len(repeat))
    parts["n_repeat_countries"] = int(repeat["Jurisdiction"].nunique())
    if repeat["Jurisdiction"].nunique() >= 2 and ss_t:
        yr = repeat["exact"].to_numpy(dtype=float)
        cr = repeat["Jurisdiction"].to_numpy()
        between, total = ss_between(yr, cr)
        observed = between / total if total else 0.0

        def repeat_draw(rng, yr=yr, cr=cr):
            b, t = ss_between(rng.permutation(yr), cr)
            return b / t if t else 0.0

        p_rep, null_rep, _ = permutation_p(observed, repeat_draw, DRAWS, seed + 2)
        parts["eta_repeat_countries"] = observed
        parts["p_repeat_countries"] = p_rep
        parts["null95_repeat"] = null_rep
    return parts


def style(ax) -> None:
    ax.set_facecolor(SURFACE)
    ax.tick_params(colors=MUTED, length=0, labelsize=8)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)


def plot_continents(continent_df: pd.DataFrame, overall: dict, path: Path, note: str) -> None:
    present = [c for c in CONTINENT_ORDER if c in set(continent_df["continent"])]
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=200, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    x = np.arange(len(present))
    width = 0.36
    metrics = [("accuracy", "Exact-match accuracy", "ci_low", "ci_high"),
               ("jaccard", "Mean Jaccard overlap", None, None)]
    for ax, (col, title, lo, hi) in zip(axes, metrics):
        for i, field in enumerate(FIELDS):
            part = continent_df[continent_df.field == field].set_index("continent").loc[present]
            offset = (i - 0.5) * (width + 0.05)
            values = part[col].to_numpy()
            ax.bar(x + offset, values, width=width, color=FIELD_COLOR[field],
                   label=field.replace("_", " "), zorder=2)
            if lo:
                low = values - part[lo].to_numpy()
                high = part[hi].to_numpy() - values
                ax.errorbar(x + offset, values, yerr=np.vstack([low, high]), fmt="none",
                            ecolor=TEXT, elinewidth=0.7, capsize=2.5, zorder=3)
            ax.axhline(overall[field][col], color=FIELD_COLOR[field], ls="--", lw=0.8, zorder=1)
        ax.set_xticks(x)
        labels = []
        for c in present:
            n = int(continent_df[(continent_df.continent == c) & (continent_df.field == FIELDS[0])]["n"].iloc[0])
            labels.append(f"{c}\n(n={n})")
        ax.set_xticklabels(labels, fontsize=8, color=TEXT)
        ax.set_ylim(0, 1.08)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.set_title(title, loc="left", fontsize=10, color=TEXT, pad=8)
        style(ax)
        ax.set_ylabel("Agreement with expert coding" if ax is axes[0] else "", fontsize=8, color=MUTED)
    axes[0].legend(frameon=False, fontsize=8, labelcolor=TEXT, loc="upper right")
    fig.suptitle("Broad method and specific method by continent", fontsize=12, color=TEXT, x=0.02, ha="left")
    fig.text(0.02, 0.01, note, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def plot_countries(country_df: pd.DataFrame, path: Path, note: str) -> None:
    names = []
    for cont in CONTINENT_ORDER:
        part = country_df[(country_df.field == FIELDS[0]) & (country_df.continent == cont)].sort_values("Jurisdiction")
        names.extend(part["Jurisdiction"].tolist())
    fig, axes = plt.subplots(1, 2, figsize=(9.6, max(4.8, 0.36 * len(names) + 1.4)), dpi=200, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    y = np.arange(len(names))
    spans = []
    start = 0
    for cont in CONTINENT_ORDER:
        n = sum(1 for name in names if country_df[(country_df.Jurisdiction == name) & (country_df.field == FIELDS[0])]["continent"].iloc[0] == cont)
        if n:
            spans.append((cont, start, start + n - 1))
            start += n
    for ax, field, title in zip(axes, FIELDS, ["Broad method", "Specific method"]):
        part = country_df[country_df.field == field].set_index("Jurisdiction").loc[names]
        for i, (cont, y0, y1) in enumerate(spans):
            ax.axhspan(y0 - 0.5, y1 + 0.5, color="#f3f2ee" if i % 2 == 0 else "#e7e6e1", zorder=0)
        acc = part["accuracy"].to_numpy()
        low = acc - part["ci_low"].to_numpy()
        high = part["ci_high"].to_numpy() - acc
        ax.errorbar(acc, y, xerr=np.vstack([low, high]), fmt="o", color=FIELD_COLOR[field],
                    ecolor=MUTED, elinewidth=0.8, capsize=2, ms=5, zorder=2)
        ax.axvline(float(part["accuracy"].mul(part["n"]).sum() / part["n"].sum()), color=FIELD_COLOR[field], ls="--", lw=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{name}  (n={int(part.loc[name, 'n'])})" for name in names], fontsize=8, color=TEXT)
        ax.set_xlim(-0.02, 1.02)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.set_xlabel("Exact-match accuracy", fontsize=8, color=MUTED)
        ax.set_title(title, loc="left", fontsize=10, color=TEXT, pad=8)
        style(ax)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    fig.suptitle("Exact-match accuracy by country, grouped by continent", fontsize=12, color=TEXT, x=0.02, ha="left")
    fig.text(0.02, 0.005, note, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def plot_variance(rows: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 3.8), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    labels = ["Between\ncontinents", "Between countries\nwith 2+ policies", "Within those\ncountries", "One policy\nper country"]
    keys = ["ss_continent", "ss_repeat_country", "ss_within_country", "ss_single_policy"]
    colors = [BLUE, GREEN, AMBER, GRAY]
    y = np.arange(len(rows))
    left = np.zeros(len(rows))
    for key, color, label in zip(keys, colors, labels):
        vals = np.array([r[key] / r["ss_total"] if r["ss_total"] else 0 for r in rows])
        ax.barh(y, vals, left=left, color=color, height=0.55, label=label, zorder=2)
        for i, (v, start) in enumerate(zip(vals, left)):
            if v >= 0.08:
                ax.text(start + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8, color="white" if key != "ss_single_policy" else TEXT)
        left += vals
    ax.set_yticks(y)
    ax.set_yticklabels([r["field"].replace("_", " ") for r in rows], fontsize=9, color=TEXT)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of variation in correct / incorrect", fontsize=8, color=MUTED)
    ax.set_title("Where the exact-match differences sit", loc="left", fontsize=11, color=TEXT, pad=8)
    style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.legend(frameon=False, fontsize=7.5, labelcolor=TEXT, ncol=2, loc="upper center",
              bbox_to_anchor=(0.5, -0.22), borderaxespad=0)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def pct(value: float) -> str:
    return "–" if value != value else f"{value:.0%}"


def write_report(summary: dict, path: Path) -> None:
    b, s = summary["fields"]["Broad_method"], summary["fields"]["Specific_method"]
    lines = [
        "# Geography of the weak method fields",
        "",
        "Question: do Broad_method and Specific_method miss more in some countries, or in some continents?",
        "",
        f"- Run: **{summary['run_label']}**. Scored policies: **{summary['n_policies']}** "
        f"({summary['n_test']} test, {summary['n_train']} train), the same policies in every run.",
        f"- Countries: {summary['n_countries']}, of which {summary['n_repeat_countries']} have two or more policies "
        f"({summary['n_single_countries']} are a single policy).",
        f"- Continents (UN M49): {', '.join(f'{c} {n}' for c, n in summary['continent_n'].items())}.",
        "- Accuracy is exact agreement of the whole label set, the same definition as `benchmark/accuracy.md`. Jaccard is partial overlap.",
        "- Primary numbers are the RAG + few-shot run, raw output. Rules do not change either method field.",
        "- Russia is coded as Europe and Turkey as Asia, following UN M49. The European Union is Europe.",
        "",
        "## Answer",
        "",
        summary["answer"],
        "",
        "## Continent accuracy, RAG + few-shot",
        "",
        "| Continent | Policies | Broad method | 95% CI | Jaccard | Specific method | 95% CI | Jaccard |",
        "|---|---|---|---|---|---|---|---|",
    ]
    broad = {r["continent"]: r for r in b["continents"]}
    spec = {r["continent"]: r for r in s["continents"]}
    for cont in CONTINENT_ORDER:
        if cont not in broad:
            continue
        br, sp = broad[cont], spec[cont]
        lines.append(
            f"| {cont} | {br['n']} | {pct(br['accuracy'])} ({br['k_exact']}/{br['n']}) | "
            f"{pct(br['ci_low'])}–{pct(br['ci_high'])} | {br['jaccard']:.2f} | "
            f"{pct(sp['accuracy'])} ({sp['k_exact']}/{sp['n']}) | "
            f"{pct(sp['ci_low'])}–{pct(sp['ci_high'])} | {sp['jaccard']:.2f} |"
        )
    lines += [
        "",
        f"Overall: Broad method {pct(b['accuracy'])} ({b['k_exact']}/{b['n']}), Jaccard {b['jaccard']:.2f}. "
        f"Specific method {pct(s['accuracy'])} ({s['k_exact']}/{s['n']}), Jaccard {s['jaccard']:.2f}.",
        "",
        "## Does continent beat chance?",
        "",
        "The statistic is the share of variation in the correct/incorrect outcome that sits between continents. "
        f"The p-value is a permutation test ({DRAWS:,} shuffles of policy outcomes, seed {SEED}): "
        "how often a random reshuffle produces a share at least this large.",
        "",
        "| Field | Between continents | 95th pct of shuffles | Permutation p | Between countries within continents | Country test |",
        "|---|---|---|---|---|---|",
    ]
    for field, row in (("Broad method", b), ("Specific method", s)):
        country_p = "not identified" if row["p_country_within"] is None else f"{row['p_country_within']:.2f}"
        lines.append(
            f"| {field} | {row['eta_continent']:.0%} | {row['null95_continent']:.0%} | {row['p_continent']:.2f} | "
            f"{row['eta_country_within']:.0%} | {country_p} |"
        )
    lines += [
        "",
        "A country test is identified only when shuffling outcomes inside a continent can change the result. "
        "With one policy per country it cannot: that country's accuracy is the document.",
        "",
        "## Countries with more than one policy",
        "",
    ]
    if summary["repeat_countries"]:
        lines += [
            "These are the only places a country rate is more than a single document.",
            "",
            "| Country | Continent | Policies | Broad method | Specific method |",
            "|---|---|---|---|---|",
        ]
        for row in summary["repeat_countries"]:
            lines.append(
                f"| {row['Jurisdiction']} | {row['continent']} | {row['n']} | "
                f"{row['broad_k']}/{row['n']} ({pct(row['broad'])}) | {row['spec_k']}/{row['n']} ({pct(row['spec'])}) |"
            )
        lines += [
            "",
            f"Among these policies, the share of Broad-method variation that sits between countries is "
            f"{b['eta_repeat_countries']:.0%} (permutation p {b['p_repeat_countries']:.2f}; "
            f"95th percentile of shuffles {b['null95_repeat']:.0%}). "
            f"For Specific method: {s['eta_repeat_countries']:.0%} (p {s['p_repeat_countries']:.2f}, "
            f"null 95th {s['null95_repeat']:.0%}).",
        ]
    else:
        lines.append("No country has more than one scored policy.")
    lines += ["", "## Country accuracy, all scored countries", "",
              "| Continent | Country | Policies | Broad method | Specific method |",
              "|---|---|---|---|---|"]
    for row in summary["countries"]:
        lines.append(
            f"| {row['continent']} | {row['Jurisdiction']} | {row['n']} | "
            f"{row['broad_k']}/{row['n']} | {row['spec_k']}/{row['n']} |"
        )
    lines += ["", "## Same continents in the other two runs", "",
              "Exact-match accuracy. A continent gap that flips across runs is not a stable geography effect.",
              "",
              "| Continent | Broad, RAG + few-shot | Broad, RAG only | Broad, few-shot only | Specific, RAG + few-shot | Specific, RAG only | Specific, few-shot only |",
              "|---|---|---|---|---|---|---|"]
    for cont in CONTINENT_ORDER:
        cells = []
        if cont not in summary["by_run"]["Broad_method"]:
            continue
        for field in FIELDS:
            for run in RUNS.values():
                cells.append(pct(summary["by_run"][field][cont][run]))
        n = summary["continent_n"][cont]
        lines.append(f"| {cont} (n={n}) | " + " | ".join(cells) + " |")
    lines += ["", "## Other core fields by continent", "",
              "Exact match, RAG + few-shot. Included so a continent that is simply hard to code is visible next to the method fields.",
              "",
              "| Continent | " + " | ".join(f.replace("_", " ") for f in CORE) + " |",
              "|---|" + "---|" * len(CORE)]
    for cont in CONTINENT_ORDER:
        if cont not in summary["core_by_continent"]:
            continue
        cells = [pct(summary["core_by_continent"][cont][field]) for field in CORE]
        lines.append(f"| {cont} | " + " | ".join(cells) + " |")
    lines += ["", "## Gold label sets", "",
              "Exact match gets harder as the expert set gets larger. If a continent has more multi-label policies, its accuracy can look worse for that reason.",
              "",
              "| Field | Gold labels | Policies | Exact match |",
              "|---|---|---|---|"]
    for row in summary["by_label_count"]:
        lines.append(f"| {row['field'].replace('_', ' ')} | {row['n_gold']} | {row['n']} | {pct(row['accuracy'])} ({row['k_exact']}/{row['n']}) |")
    lines += ["", "| Continent | Mean gold Broad labels | Mean gold Specific labels |", "|---|---|---|"]
    for cont in CONTINENT_ORDER:
        if cont not in summary["label_depth"]:
            continue
        d = summary["label_depth"][cont]
        lines.append(f"| {cont} | {d['Broad_method']:.2f} | {d['Specific_method']:.2f} |")
    if summary.get("gold_broad"):
        lines += ["", "## Expert Broad_method label", "",
                  "Exact match, RAG + few-shot. A continent gap can be the mix of labels rather than the place.",
                  "",
                  "| Expert label | Policies | Exact match |",
                  "|---|---|---|"]
        for row in summary["gold_broad"]:
            lines.append(f"| {row['label']} | {row['n']} | {pct(row['accuracy'])} ({row['k']}/{row['n']}) |")
    if summary.get("test_only"):
        lines += ["", "## Test policies only", "",
                  "The same continent permutation, restricted to the test split.",
                  "",
                  "| Field | Policies | Exact match | Between continents | Permutation p |",
                  "|---|---|---|---|---|"]
        for field in FIELDS:
            row = summary["test_only"][field]
            lines.append(
                f"| {field.replace('_', ' ')} | {row['n']} | {pct(row['accuracy'])} | "
                f"{row['eta_continent']:.0%} | {row['p_continent']:.2f} |"
            )
    if summary.get("documents"):
        doc = summary["documents"]
        lines += ["", "## One row per source document", "",
                  f"Shared documents collapsed from {summary['n_policies']} policy rows to {doc['n_documents']} documents. "
                  "The continent permutation is rerun on the document means.",
                  "",
                  "| Field | Between continents | Permutation p |",
                  "|---|---|---|"]
        for field in FIELDS:
            row = doc["fields"][field]
            lines.append(f"| {field.replace('_', ' ')} | {row['eta_continent']:.0%} | {row['p_continent']:.2f} |")
    if summary["shared_documents"]:
        lines += ["", "## Shared documents", "",
                  "Rows that share a source document are not independent country observations.", ""]
        for group, rows in summary["shared_documents"].items():
            lines.append(f"- Group {group}: " + "; ".join(rows))
    lines += [
        "",
        "## How to read this",
        "",
        "- The Wilson intervals are wide because most continents and almost every country have a handful of policies. Overlapping intervals mean the plot does not show a reliable gap.",
        "- The country permutation is unidentified when each country contributes one policy: reshuffling inside the continent does not change the country-level sum of squares.",
        "- Policies without a readable document are already omitted, in every run. Train rows are in the scored set; the test-only permutation is reported beside the full one.",
        "- Rows that share a source document are collapsed to one observation in the document check, so one text coded for several countries is not counted several times.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def document_rows(part: pd.DataFrame) -> pd.DataFrame:
    """One observation per source document. A shared document keeps its mean exact match."""
    group = part["shared_document_group"].fillna("").str.strip()
    counts = group.value_counts()
    shared_ids = set(counts[counts >= 2].index) - {""}
    key = part["sheet_row"].where(~group.isin(shared_ids), group)
    rows = []
    for _, g in part.groupby(key, sort=False):
        for continent, piece in g.groupby("continent", observed=True):
            rows.append({
                "continent": str(continent),
                "exact": float(piece["exact"].mean()),
                "n_rows": int(len(piece)),
            })
    return pd.DataFrame(rows)


def continent_on_units(y: np.ndarray, continent: np.ndarray, seed: int) -> dict:
    between, total = ss_between(y, continent)
    observed = between / total if total else 0.0

    def draw(rng, y=y, continent=continent):
        b, t = ss_between(rng.permutation(y), continent)
        return b / t if t else 0.0

    p, null95, _ = permutation_p(observed, draw, DRAWS, seed)
    return {"eta_continent": observed, "p_continent": p, "null95_continent": null95, "n": int(len(y))}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, default=PRED)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--label", default="rag-few-shot-study-full")
    args = parser.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    pred_dir = args.predictions

    data = load_policies(pred_dir)
    primary = data[data.run == RUNS[PRIMARY]].copy()
    methods = primary[primary.field.isin(FIELDS)].copy()
    n_policies = methods[methods.field == FIELDS[0]]["sheet_row"].nunique()

    for field in FIELDS:
        part = methods[methods.field == field]
        print(f"{field}: {int(part['exact'].sum())}/{len(part)} exact, Jaccard {float(part['jaccard'].mean()):.4f}")
    rules_same = True
    for run in RUNS:
        rules_path = pred_dir / f"{run}_rules.csv"
        if not rules_path.exists():
            continue
        rules = pd.read_csv(rules_path, dtype=str, encoding="utf-8-sig").fillna("")
        raw = pd.read_csv(pred_dir / f"{run}.csv", dtype=str, encoding="utf-8-sig").fillna("")
        for field in FIELDS:
            if not rules.set_index("sheet_row")[field].equals(raw.set_index("sheet_row")[field]):
                rules_same = False

    continent_rows = []
    country_rows = []
    for field in FIELDS:
        part = methods[methods.field == field]
        c = group_accuracy(part, ["continent"])
        c.insert(0, "field", field)
        continent_rows.append(c)
        k = group_accuracy(part, ["continent", "Jurisdiction"])
        k.insert(0, "field", field)
        country_rows.append(k)
    continent_df = pd.concat(continent_rows, ignore_index=True)
    country_df = pd.concat(country_rows, ignore_index=True)
    continent_df["continent"] = pd.Categorical(continent_df["continent"], CONTINENT_ORDER, ordered=True)
    continent_df = continent_df.sort_values(["field", "continent"])
    country_df["continent"] = pd.Categorical(country_df["continent"], CONTINENT_ORDER, ordered=True)
    country_df = country_df.sort_values(["continent", "Jurisdiction", "field"])

    field_stats = {}
    variance_rows = []
    for i, field in enumerate(FIELDS):
        part = methods[methods.field == field].sort_values("sheet_row")
        stats = tests_for(part, SEED + i * 10)
        stats["field"] = field
        stats["n"] = int(len(part))
        stats["k_exact"] = int(part["exact"].sum())
        stats["accuracy"] = float(part["exact"].mean())
        stats["jaccard"] = float(part["jaccard"].mean())
        stats["continents"] = continent_df[continent_df.field == field].to_dict("records")
        field_stats[field] = stats
        variance_rows.append(stats)

    # repeat-country table
    sizes = methods[methods.field == FIELDS[0]].groupby("Jurisdiction").size()
    repeat_names = sorted(sizes[sizes >= 2].index)
    repeat_countries = []
    for name in repeat_names:
        rec = {"Jurisdiction": name, "n": int(sizes[name])}
        for field, prefix in (("Broad_method", "broad"), ("Specific_method", "spec")):
            row = country_df[(country_df.Jurisdiction == name) & (country_df.field == field)].iloc[0]
            rec["continent"] = row["continent"]
            rec[prefix] = float(row["accuracy"])
            rec[f"{prefix}_k"] = int(row["k_exact"])
        repeat_countries.append(rec)

    countries = []
    for name, n in sizes.sort_values(ascending=False).items():
        rec = {"Jurisdiction": name, "n": int(n)}
        for field, prefix in (("Broad_method", "broad"), ("Specific_method", "spec")):
            row = country_df[(country_df.Jurisdiction == name) & (country_df.field == field)].iloc[0]
            rec["continent"] = str(row["continent"])
            rec[prefix] = float(row["accuracy"])
            rec[f"{prefix}_k"] = int(row["k_exact"])
            rec[f"{prefix}_jaccard"] = float(row["jaccard"])
        countries.append(rec)
    countries.sort(key=lambda r: (CONTINENT_ORDER.index(r["continent"]), r["Jurisdiction"]))

    by_run = {field: {} for field in FIELDS}
    for field in FIELDS:
        for cont, part in data[data.field == field].groupby("continent"):
            by_run[field][str(cont)] = {run: float(g["exact"].mean()) for run, g in part.groupby("run")}

    core_by_continent = {}
    for cont, part in primary.groupby("continent"):
        core_by_continent[str(cont)] = {field: float(g["exact"].mean()) for field, g in part.groupby("field")}

    label_rows = []
    depth = {}
    for field in FIELDS:
        part = methods[methods.field == field]
        for n_gold, g in part.groupby("n_gold"):
            label_rows.append({
                "field": field, "n_gold": int(n_gold), "n": int(len(g)),
                "k_exact": int(g["exact"].sum()), "accuracy": float(g["exact"].mean()),
            })
    for cont, part in methods.groupby("continent"):
        depth[str(cont)] = {field: float(g["n_gold"].mean()) for field, g in part.groupby("field")}

    one = methods[methods.field == FIELDS[0]]
    shared = {}
    for group, g in one.groupby("shared_document_group"):
        if not str(group).strip() or len(g) < 2:
            continue
        shared[str(group)] = [f"{r.Jurisdiction} row {r.sheet_row}" for r in g.itertuples()]

    # single-label subset, to see whether continent gaps are just harder sets
    single_label = {}
    for field in FIELDS:
        part = methods[(methods.field == field) & (methods.n_gold == 1)]
        single_label[field] = {
            "n": int(len(part)),
            "accuracy": float(part["exact"].mean()) if len(part) else float("nan"),
            "by_continent": {str(c): {"n": int(len(g)), "accuracy": float(g["exact"].mean())}
                             for c, g in part.groupby("continent")},
        }

    overall = {
        field: {"accuracy": field_stats[field]["accuracy"], "jaccard": field_stats[field]["jaccard"]}
        for field in FIELDS
    }
    # answer, written from the tests rather than from the bar heights
    bits = []
    for field, label in (("Broad_method", "Broad method"), ("Specific_method", "Specific method")):
        st = field_stats[field]
        if st["p_continent"] < 0.05:
            bits.append(
                f"{label} does cluster by continent (between-continent share {st['eta_continent']:.0%}, "
                f"permutation p {st['p_continent']:.2f})."
            )
        else:
            bits.append(
                f"{label} does not cluster by continent: {st['eta_continent']:.0%} of the correct/incorrect "
                f"variation sits between continents, and {st['null95_continent']:.0%} arises from a random "
                f"reshuffle at least 5% of the time (permutation p {st['p_continent']:.2f})."
            )
    if field_stats[FIELDS[0]]["p_repeat_countries"] >= 0.05 and field_stats[FIELDS[1]]["p_repeat_countries"] >= 0.05:
        bits.append(
            f"The {len(repeat_countries)} countries with two or more policies also do not differ from each other "
            "beyond chance, on either field."
        )
    elif any(field_stats[f]["p_repeat_countries"] < 0.05 for f in FIELDS):
        which = [f.replace("_", " ") for f in FIELDS if field_stats[f]["p_repeat_countries"] < 0.05]
        bits.append(
            "Countries with two or more policies differ more than chance on " + " and ".join(which) + "."
        )
    bits.append(
        f"{int((sizes == 1).sum())} of {len(sizes)} countries contribute one policy, so those country rates are a single document."
    )
    answer = " ".join(bits)

    test_only = {}
    test_methods = methods[methods["split"] == "test"]
    for i, field in enumerate(FIELDS):
        part = test_methods[test_methods.field == field].sort_values("sheet_row")
        stats = tests_for(part, SEED + 100 + i * 10)
        test_only[field] = {
            "n": int(len(part)),
            "accuracy": float(part["exact"].mean()) if len(part) else float("nan"),
            "eta_continent": stats["eta_continent"],
            "p_continent": stats["p_continent"],
            "p_country_within": stats["p_country_within"],
            "p_repeat_countries": stats.get("p_repeat_countries"),
        }

    documents = {"n_documents": None, "fields": {}}
    for i, field in enumerate(FIELDS):
        collapsed = document_rows(methods[methods.field == field])
        documents["n_documents"] = int(len(collapsed))
        documents["fields"][field] = continent_on_units(
            collapsed["exact"].to_numpy(dtype=float), collapsed["continent"].to_numpy(), SEED + 200 + i * 10,
        )

    gold_broad = []
    broad = methods[methods.field == "Broad_method"]
    for label, g in broad.groupby("gold"):
        gold_broad.append({
            "label": label if str(label).strip() else "(none)",
            "n": int(len(g)),
            "k": int(g["exact"].sum()),
            "accuracy": float(g["exact"].mean()),
        })
    gold_broad.sort(key=lambda row: (-row["n"], row["label"]))

    continent_n = {str(c): int(n) for c, n in one.groupby("continent").size().items()}
    summary = {
        "run_label": args.label,
        "n_policies": int(n_policies),
        "n_test": int((one["split"] == "test").sum()),
        "n_train": int((one["split"] == "train").sum()),
        "n_countries": int(len(sizes)),
        "n_repeat_countries": int(len(repeat_names)),
        "n_single_countries": int((sizes == 1).sum()),
        "continent_n": continent_n,
        "rules_same": rules_same,
        "answer": answer,
        "fields": {
            field: {k: v for k, v in field_stats[field].items() if k != "continents"} | {
                "continents": [
                    {kk: (str(vv) if kk == "continent" else (float(vv) if isinstance(vv, (float, np.floating)) else int(vv) if isinstance(vv, (int, np.integer)) else vv))
                     for kk, vv in row.items()}
                    for row in field_stats[field]["continents"]
                ]
            }
            for field in FIELDS
        },
        "repeat_countries": repeat_countries,
        "countries": countries,
        "by_run": by_run,
        "core_by_continent": core_by_continent,
        "by_label_count": label_rows,
        "label_depth": depth,
        "single_label": single_label,
        "shared_documents": shared,
        "test_only": test_only,
        "documents": documents,
        "gold_broad": gold_broad,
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
    # fix continent records that may still hold categorical strings already converted
    continent_df.to_csv(out / "continent_accuracy.csv", index=False)
    country_df.to_csv(out / "country_accuracy.csv", index=False)
    variance = pd.DataFrame([{
        "field": r["field"],
        "eta_continent": r["eta_continent"],
        "null95_continent": r["null95_continent"],
        "p_continent": r["p_continent"],
        "eta_country_within": r["eta_country_within"],
        "p_country_within": r["p_country_within"],
        "country_test_identified": r["country_test_identified"],
        "eta_repeat_countries": r.get("eta_repeat_countries"),
        "p_repeat_countries": r.get("p_repeat_countries"),
        "ss_continent": r["ss_continent"],
        "ss_repeat_country": r["ss_repeat_country"],
        "ss_within_country": r["ss_within_country"],
        "ss_single_policy": r["ss_single_policy"],
        "ss_total": r["ss_total"],
    } for r in variance_rows])
    variance.to_csv(out / "variance.csv", index=False)
    policy = methods.pivot_table(
        index=["sheet_row", "Jurisdiction", "Iso", "continent", "Document_full_title", "shared_document_group"],
        columns="field", values=["exact", "jaccard", "n_gold", "gold", "pred"], aggfunc="first",
    )
    policy.columns = [f"{a}_{b}" for a, b in policy.columns]
    policy.reset_index().to_csv(out / "policy_scores.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    write_report(summary, out / "geography.md")
    note = (f"RAG + few-shot, raw output, {n_policies} policies ({args.label}). "
            "Dashed lines: overall accuracy. Whiskers: 95% Wilson interval. Continents: UN M49.")
    plot_continents(continent_df, overall, out / "continent_accuracy.png", note)
    plot_countries(country_df, out / "country_accuracy.png",
                   "RAG + few-shot, raw output. Whiskers: 95% Wilson interval. Dashed line: overall accuracy. "
                   "A country with one policy is one document, so its interval covers nearly the whole axis.")
    plot_variance(variance_rows, out / "variance_shares.png")
    print(summary["answer"])
    print("--- continents ---")
    print(continent_df.to_string(index=False))
    print("--- repeat countries ---")
    print(pd.DataFrame(repeat_countries).to_string(index=False))
    print("--- variance ---")
    print(variance.to_string(index=False))
    print("--- label depth ---")
    print(depth)
    print("--- by label count ---")
    print(pd.DataFrame(label_rows).to_string(index=False))
    print("--- single label ---")
    print(json.dumps(single_label, indent=2))
    print("--- core ---")
    print(pd.DataFrame(core_by_continent).T.reindex(columns=CORE).to_string())
    print("--- by run broad ---")
    print(pd.DataFrame(by_run["Broad_method"]).T.to_string())
    print("--- by run specific ---")
    print(pd.DataFrame(by_run["Specific_method"]).T.to_string())
    print("--- shared ---", shared)
    print("rules unchanged:", rules_same)


if __name__ == "__main__":
    main()
