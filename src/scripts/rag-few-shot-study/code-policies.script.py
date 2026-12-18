#!/usr/bin/env python3
"""Code all policies with a working policy PDF: RAG + few-shot and its two control runs.

    combined       prompt v2 + worked examples + RAG
    rag_only       prompt v2 + RAG                      (control: no examples)
    few_shot_only  prompt v2 + worked examples          (control: no RAG)

Everything else is identical: policies, cached document text, prompt, model, token budget.
The parts already exist and are reused: prompt v2 (prompt-optimization), example format
(few-shot), retrieval, RAG, model call and output (baseline).

With RAG, every chunk of the whole document is scored and all relevant chunks are sent as long
as they fit into 24,000 tokens (``full_rag.py``); documents up to 6,000 tokens are sent in full.
Without RAG, the text is the document up to the same 24,000 tokens, cut after its beginning.
The baseline's keyword excerpt is not used, because it selects relevant passages too.
Rows where the limit was exceeded are marked (``limit_exceeded``) and not benchmarked.

Only title, country, year and link of a policy are passed on, so its expert coding cannot
reach the model. Examples are never coded (see ``study.py``).

Usage:
    python src/scripts/rag-few-shot-study/code-policies.script.py --list
    python src/scripts/rag-few-shot-study/code-policies.script.py                    # all three runs
    python src/scripts/rag-few-shot-study/code-policies.script.py --run combined     # one run
    python src/scripts/rag-few-shot-study/code-policies.script.py --limit 32         # test policies first

Output: results/rag-few-shot-study-full/<run>.csv (results of the 6,000-token runs stay in rag-few-shot-study). Runs can be stopped and continued. Baseline
options (--model, --max-doc-tokens, --retriever, --force, ...) are passed on; use the same
ones for all three runs.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import full_rag  # noqa: E402
import study  # noqa: E402

# Ollama's alias for qwen2.5:7b (same model ID), so comparable with the earlier runs.
MODEL = "qwen2.5"
NO_TOKEN_LIMIT = 10_000_000
FIXED_OPTIONS = ["--input", "retrieved", "--split", "all", "--context", "rag", "--no-text", "skip"]
DEFAULT_PROMPT = "v2"
# v3 = Elina's updated LLM codebook (Draft v0.3); its runs go to their own folder.
OUTPUT_DIRS = {"v2": study.STUDY_RESULTS, "v3": study.RESULTS / "rag-few-shot-study-codebook-v3"}
RAG_NOTE = (" (selected passages: the document's own summary section if it has one, its beginning, and the passages "
            "relevant to the coding questions; [...] marks gaps)")
FULL_NOTE = " (complete document)"
BEGINNING_NOTE = " (shortened: only the beginning of a long document)"


def source_preparer(baseline, use_rag: bool):
    """The baseline's prepare_source (download, cache, input type) with this run's context."""
    full_document = baseline.prepare_source
    build = full_rag.source_builder(baseline, use_rag)

    def prepare(fl, policy, args, session, overrides, retriever=None) -> dict:
        no_limit = argparse.Namespace(**{**vars(args), "max_doc_tokens": NO_TOKEN_LIMIT})
        source = full_document(fl, policy, no_limit, session, overrides, None)
        text = source["text"]
        if not text:
            return source
        built = build(fl, source, text, args.max_doc_tokens, retriever)
        built["rebuild"] = lambda cap: build(fl, source, text, cap, retriever)
        return built
    return prepare


def install(baseline, fl, use_rag: bool, context: int | None = None) -> None:
    """Prepare sources, call the model without silent truncation, track exceeded limits."""
    baseline.EXTRA_COLUMNS = [*baseline.EXTRA_COLUMNS, *full_rag.TRACK_COLUMNS]
    baseline.prepare_source = source_preparer(baseline, use_rag)
    stats: dict = {}
    fl.call_model = full_rag.strict_call(fl, stats)

    def rebuild(source: dict, cap: int) -> dict:
        return {**source["rebuild"](cap), "rebuild": source["rebuild"]}

    tracked = full_rag.track(baseline.code_one, rebuild, stats)

    def code_one(fl_, policy, source, instructions, allowed, args, num_ctx, schema):
        # a document sent in full is not an excerpt
        baseline.RAG_NOTE = FULL_NOTE if source.get("excerpted") == "rag+full" else RAG_NOTE
        return tracked(fl_, policy, source, instructions, allowed, args, context or num_ctx, schema)
    baseline.code_one = code_one


def code(run: str, policies: list[dict], examples: list[dict], output_dir: Path, options: list[str],
         prompt: str = DEFAULT_PROMPT) -> None:
    name, use_examples, use_rag = study.RUNS[run]
    print(f"\n=== {name} ===")
    baseline = study.load_script(study.SCRIPTS / "baseline" / "baseline.script.py", "baseline_script")
    fl = baseline.load_script(baseline.FIRST_LOOP, "first_loop")
    few_shot = study.load_script(study.SCRIPTS / "few-shot" / "examples.py", "few_shot_examples")

    identity = [{column: policy[column] for column in fl.IDENTITY_COLUMNS} for policy in policies]
    fl.load_policies = lambda path: identity
    if use_examples:
        prompt_v2 = baseline.instructions_for
        baseline.instructions_for = lambda version, base: (
            prompt_v2(version, base) + "\n" + few_shot.render_examples(examples, fl.MODEL_FIELDS))
    install(baseline, fl, use_rag, fl.OLLAMA_CONTEXT_CAP)
    baseline.EXCERPT_NOTE = BEGINNING_NOTE
    # A PDF that could not be fetched this time is tried again on the next run.
    is_done = baseline.is_done
    baseline.is_done = lambda row: (
        is_done(row) and row.get("input_type") != "no_text" and study.is_coded_as(run, row))

    output = baseline.main(
        ["--model", MODEL, "--max-doc-tokens", str(full_rag.MAX_DOC_TOKENS), *options, *FIXED_OPTIONS,
         "--prompt", prompt, "--output", str(output_dir / f"{run}.csv")], fl=fl)

    rows = study.read_csv(output)
    failed = [row["sheet_row"] for row in rows if row["model_error"]]
    not_pdf = [row["sheet_row"] for row in rows
               if not row["input_type_reason"].startswith("pdf") and row["sheet_row"] not in failed]
    if not_pdf:
        print("No PDF this time (check input_type; run again to retry failed downloads): rows " + ", ".join(not_pdf))
    exceeded = [row["sheet_row"] for row in rows if row.get("limit_exceeded") == "yes"]
    print(f"Token limit exceeded, not benchmarked: {len(exceeded)} rows {', '.join(exceeded)}")
    if failed:
        print("Errors (run again to retry): rows " + ", ".join(failed))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("--run", choices=[*study.RUNS, "all"], default="all")
    parser.add_argument("--list", action="store_true", help="Show the selected policies and examples, then stop")
    parser.add_argument("--prompt", choices=sorted(OUTPUT_DIRS), default=DEFAULT_PROMPT,
                        help="v2 = original codebook + v2 clarifications (default); v3 = updated LLM codebook "
                             "(Draft v0.3), written to results/rag-few-shot-study-codebook-v3/")
    parser.add_argument("--output-dir", type=Path, help="Default: the folder of the prompt version")
    args, options = parser.parse_known_args(argv)
    output_dir = args.output_dir or OUTPUT_DIRS[args.prompt]
    # The baseline rewrites the output with the selected rows only, so a subset would delete finished rows.
    if any(option.startswith(("--row", "--ou", "--pr")) for option in options):
        raise SystemExit("Use --output-dir instead of --output; --rows is not supported (test policies come first, "
                         "use --limit)")

    policies, examples = study.load_study()
    print(f"Policies with a working PDF: {len(policies)}, test policies first")
    print(f"Examples: {len(examples)}")
    for policy, (_, reason) in zip(examples, study.EXAMPLES):
        print(f"    row {policy['sheet_row']} {policy['Document_full_title']} - {reason}")
    if args.list:
        for policy in policies:
            print(f"{policy['sheet_row']:>4} {policy['Jurisdiction']} | {policy['Document_full_title']}")
        return
    for run in study.RUNS if args.run == "all" else [args.run]:
        code(run, policies, examples, output_dir, options, args.prompt)


if __name__ == "__main__":
    main()
