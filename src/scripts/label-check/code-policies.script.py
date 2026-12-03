#!/usr/bin/env python3
"""Code policies as in rag-few-shot-study, then let the model prove every label with a quote.

Same run, prompt, examples, RAG and token limit; a second question in the same conversation
(document still in the model's cache, so it is cheap) asks for every label of a multi-label
answer, and for a coded target:
    quote   a verbatim passage
    role    this policy itself establishes it / only mentioned or planned / other policy / not in text
Labels without "this_policy" or without a quote that is really in the document text are dropped in
code (pruning.py). The check can only remove labels, so the original answer stays in <run>.csv and
the decisions in <run>_checks.jsonl; benchmark.script.py shows every step separately.

Usage:
    python3 src/scripts/label-check/code-policies.script.py --split train --limit 5
    python3 src/scripts/label-check/code-policies.script.py --run combined --split train
Output: results/label-check/. Can be stopped and continued.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rag-few-shot-study"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pruning  # noqa: E402
import study  # noqa: E402

script = study.load_script(study.SCRIPTS / "rag-few-shot-study" / "code-policies.script.py", "study_code_policies")
OUT = study.RESULTS / "label-check"
NUM_PREDICT = 1536
PLACEHOLDER = "I have read the document."  # neutral: the model does not see its own coding
QUESTION = """Now check labels for this policy, using only the source text above. For every label give
- quote: a verbatim passage of at most 20 words, original language, that shows it. Empty if there is none.
- role: this_policy = this policy itself establishes, funds, sets or regulates it; only_mentioned_or_planned = background, an option, or announced for later; other_policy = it belongs to another policy; not_in_text.
Most policies have one or two instrument types, so be strict: naming or supporting something in general terms is not establishing it. For "target", the quote must contain the number.

Labels:
{labels}

Also choose the single most important instrument type of this policy from the instrument labels (main_instrument), or "none".
Return one JSON object with the keys {keys}, main_instrument."""


def schema(keys: dict[str, str], instruments: list[str]) -> dict:
    item = {"type": "object", "properties": {"quote": {"type": "string"}, "role": {"type": "string", "enum": pruning.ROLES}},
            "required": ["quote", "role"]}
    main = {"type": "string", "enum": [*instruments, "none"]}
    return {"type": "object", "properties": {**{k: item for k in keys}, "main_instrument": main},
            "required": [*keys, "main_instrument"]}


def check(fl, args, instructions: str, prompt: str, text: str, row: dict, num_ctx: int) -> dict:
    """{"decision": {label: {quote, role, found}}, "main": {...}, "error": ""} for the labels of a coded row."""
    wanted = pruning.candidates(row)
    labels = [(f"{field}: {label}", label) for field, found in wanted.items() for label in found]
    if not labels:
        return {"decision": {}, "main": {}, "error": ""}
    keys = {f"l{i:02d}": label for i, (_, label) in enumerate(labels, 1)}
    listing = "\n".join(f"{key} = {name}" for key, (name, _) in zip(keys, labels))
    instruments = wanted.get(pruning.INSTRUMENTS, [])
    body = {"model": args.model, "stream": False, "format": schema(keys, instruments), "keep_alive": fl.OLLAMA_KEEP_ALIVE,
            "truncate": False, "shift": False,
            "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": prompt},
                         {"role": "assistant", "content": PLACEHOLDER},
                         {"role": "user", "content": QUESTION.format(labels=listing, keys=", ".join(keys))}],
            "options": {"temperature": args.temperature, "seed": fl.OLLAMA_SEED, "num_ctx": num_ctx,
                        "num_predict": NUM_PREDICT}}
    try:
        response = fl.requests.post(f"{args.host.rstrip('/')}/api/chat", json=body, timeout=3 * fl.OLLAMA_CHAT_TIMEOUT)
        response.raise_for_status()
        answer = fl.parse_json_object(response.json()["message"]["content"])
    except Exception as exc:
        return {"decision": {}, "main": {}, "error": f"{type(exc).__name__}: {exc}"[:200]}
    document, decision = pruning.normalise(text), {}
    for key, label in keys.items():
        item = answer.get(key) if isinstance(answer.get(key), dict) else {}
        quote = str(item.get("quote", ""))
        decision[label] = {"role": item.get("role", ""), "quote": quote, "found": pruning.quote_found(quote, document)}
    main = answer.get("main_instrument")
    return {"decision": decision, "main": {pruning.INSTRUMENTS: main} if main in instruments else {}, "error": ""}


def install_check(checks_file: Path) -> None:
    """Wrap the study's install, so that every coded row is checked right after the coding call."""
    real_install = script.install

    def install(baseline, fl, use_rag, context=None):
        real_install(baseline, fl, use_rag, context)
        real_call, real_code_one, last = fl.call_model, baseline.code_one, {}

        def call(host, model, instructions, prompt, num_ctx, temperature):
            last.update(instructions=instructions, prompt=prompt, num_ctx=num_ctx)
            return real_call(host, model, instructions, prompt, num_ctx, temperature)

        def code_one(fl_, policy, source, instructions, allowed, args, num_ctx, schema_):
            last.clear()
            row = real_code_one(fl_, policy, source, instructions, allowed, args, num_ctx, schema_)
            if last and not row["model_error"]:
                # quotes must come from the text the model read, which is inside the last prompt
                record = check(fl_, args, last["instructions"], last["prompt"], last["prompt"], row, last["num_ctx"])
                with checks_file.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps({"sheet_row": policy["sheet_row"], "coded_at": row["coded_at"], **record},
                                            ensure_ascii=False) + "\n")
            return row

        fl.call_model, baseline.code_one = call, code_one

    script.install = install


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", choices=list(study.RUNS), default=study.COMBINED)
    parser.add_argument("--split", choices=["train", "test", "all"], default="all")
    parser.add_argument("--limit", type=int, default=0, help="At most this many unfinished policies (0 = all)")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args(argv)
    policies, examples = study.load_study()
    if args.split != "all":
        split = {row["sheet_row"]: row["split"] for row in study.read_csv(study.SPLIT_FILE)}
        # the baseline rewrites the output with the selected rows only, so each split has its own file
        policies = [p for p in policies if split[p["sheet_row"]] == args.split]
    folder = args.output_dir / args.split
    folder.mkdir(parents=True, exist_ok=True)
    install_check(folder / f"{args.run}_checks.jsonl")
    script.code(args.run, policies, examples, folder, ["--limit", str(args.limit)] if args.limit else [])


if __name__ == "__main__":
    main()
