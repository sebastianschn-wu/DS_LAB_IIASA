"""Shared by the coding and the benchmark script: paths, runs, policies and examples."""

from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPO_ROOT / "src" / "scripts"
GOLD = REPO_ROOT / "data" / "processed" / "gold_standard_clean.csv"
SPLIT_FILE = REPO_ROOT / "src" / "resources" / "train_test_split.csv"
RESULTS = REPO_ROOT / "results"
STUDY_RESULTS = RESULTS / "rag-few-shot-study-full"  # 6,000-token runs: results/rag-few-shot-study
ENCODING = "utf-8-sig"

# run -> (name in the reports, examples in the prompt, RAG)
COMBINED, RAG_ONLY, FEW_SHOT_ONLY = "combined", "rag_only", "few_shot_only"
RUNS = {
    COMBINED: ("RAG + few-shot", True, True),
    RAG_ONLY: ("RAG only", False, True),
    FEW_SHOT_ONLY: ("few-shot only", True, False),
}

# Evidence that a link gives a readable PDF: the first loop (all policies), then the runs
# with the RAG retrieval code (test policies), oldest first.
FIRST_LOOP_RUN = RESULTS / "first_loop_coding.csv"
RETRIEVAL_RUNS = [
    RESULTS / "baseline" / "retrieved_v1_test.csv",
    RESULTS / "baseline" / "retrieved_v2_test_rules.csv",
    RESULTS / "baseline" / "retrieved_v2_rag2_document_policies_test_rules.csv",
]

# (sheet row, what the example shows). Frameworks first: most policies with a PDF are
# NDCs, climate laws and strategies. Rows 19, 43, 104 and 118 are few-shot examples;
# few-shot row 73 has a working PDF, so it is coded and 118 covers its case here.
EXAMPLES = [
    ("216", "NDC: framework, regulatory, non-binding emissions target (South Africa)"),
    ("19", "climate law: framework, binding emissions target (Australia)"),
    ("192", "programme/strategy without target: framework, Other (Mexico)"),
    ("43", "regulatory instrument for CO2 storage, no target (EU CCS Directive)"),
    ("118", "supply-side economic instrument with funding (France 2030)"),
    ("104", "demand-side instrument, public procurement (Canada)"),
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding=ENCODING) as handle:
        return list(csv.DictReader(handle))


def load_script(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def policies_with_working_pdf() -> set[str]:
    """Sheet rows whose link returned a readable PDF; the most recent run decides."""
    works: dict[str, bool] = {}
    for row in read_csv(FIRST_LOOP_RUN):
        is_pdf_link = row["Link"].split("?")[0].split("#")[0].lower().endswith(".pdf")
        read_in_full = is_pdf_link and row["source_used"] == "document"
        # only the PDF reader stops early, so a lower bound means "a PDF, but too long"
        long_pdf = row["tokens_lower_bound"] == "yes"
        works[row["sheet_row"]] = read_in_full or long_pdf
    for run in RETRIEVAL_RUNS:
        for row in read_csv(run):
            works[row["sheet_row"]] = row["input_type_reason"].startswith("pdf")
    return {sheet_row for sheet_row, ok in works.items() if ok}


def load_study() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """(policies to code, test policies first; example policies with their expert coding)."""
    split = {row["sheet_row"]: row for row in read_csv(SPLIT_FILE)}
    rows = read_csv(GOLD)
    coded = policies_with_working_pdf()
    policies = [row for row in rows if row["sheet_row"] in coded]
    policies.sort(key=lambda row: split[row["sheet_row"]]["split"] != "test")  # stable

    coded_documents = {split[row]["group"] for row in coded}
    by_row = {row["sheet_row"]: row for row in rows}
    examples = []
    for row, _ in EXAMPLES:
        if row in coded or split[row]["group"] in coded_documents or split[row]["split"] != "train":
            raise SystemExit(f"Example row {row} is coded, shares a document with a coded policy or is not train")
        # pandas wrote amounts as floats: 150000000.0 -> 150000000
        examples.append({key: value.removesuffix(".0") for key, value in by_row[row].items()})
    return policies, examples


def is_coded_as(run: str, row: dict[str, str]) -> bool:
    """Did this row really get the context of its run (RAG or no RAG)?"""
    return row.get("excerpted", "").startswith("rag") == RUNS[run][2]
