"""RAG that sends (nearly) every relevant chunk, and tracking of exceeded limits.

``relevant_context``  every chunk of the whole document is scored as in the baseline RAG (same chunks,
                      retriever and relevance threshold), but all relevant chunks are sent as long as they
                      fit, instead of filling a small budget with a 30% cap per question. Documents up to
                      ``SHORT_DOC_TOKENS`` are sent in full. A short frame (summary or introduction and the
                      beginning) is always included.
``strict_call``       Ollama call that refuses a prompt that doesn't fit, instead of cutting it silently.
``track``             code_one with tracking: if the prompt overflows, the document text is shortened until
                      it fits, and the row is marked.

Columns added to the results: relevant_tokens, relevant_sent_tokens, prompt_tokens (real count from Ollama),
document_cut (text left out, RAG runs: relevant chunks; no-RAG runs: end of the document), limit_exceeded,
limit_reason. ``limit_exceeded`` is "yes" if relevant chunks were dropped or the text had to be shortened
because of the context window. Benchmarks omit those rows, and rows where RAG found no relevant text
(``omit_reason``).
"""

from __future__ import annotations

import re

MAX_DOC_TOKENS = 24_000  # document text in estimated tokens; prompt, examples and answer fit next to it
SHORT_DOC_TOKENS = 6_000  # sent in full
FRAME_TOKENS = 1_800  # summary/introduction plus beginning
MIN_BEGINNING = 600
SHRINK_MARGIN = 1.05
MAX_SHRINK_STEPS = 8
TRACK_COLUMNS = ["relevant_tokens", "relevant_sent_tokens", "prompt_tokens", "document_cut", "limit_exceeded",
                 "limit_reason"]
_OVERFLOW = re.compile(r"\((\d+) tokens\) exceeds the available context size \((\d+) tokens\)")


def omit_reason(row: dict) -> str:
    """Why benchmarks omit a result row in every run, or "": exceeded limit, or RAG found nothing relevant."""
    reasons = [row.get("limit_reason") or "token limit exceeded"] if row.get("limit_exceeded") == "yes" else []
    if not row.get("model_error") and row.get("relevant_tokens") == "0":
        reasons.append("RAG found no relevant text")
    return "; ".join(reasons)


class ContextOverflow(RuntimeError):
    pass


def relevant_context(rag, text: str, cap: int, estimate, retriever) -> tuple[str, dict]:
    """(context of at most ``cap`` tokens, report). ``cap`` is in estimated tokens."""
    total = estimate(text)
    if total <= min(SHORT_DOC_TOKENS, cap):
        return text, {"kind": "full", "relevant": total, "sent": total, "dropped": 0}

    chunks = rag.chunk(text, estimate)
    noise = [rag.is_noise(c) for c in chunks]
    sizes = [estimate(c) + 1 for c in chunks]

    # relevance: as in rag.build_context
    best: dict[int, float] = {}
    for row in retriever.scores(chunks, list(rag.QUERIES.values())):
        for index, z in enumerate(rag._zscores(row)):
            if z >= rag.MIN_Z and row[index] > 0 and not noise[index]:
                best[index] = max(best.get(index, 0.0), z)
    relevant = sum(sizes[i] for i in best)

    # frame, smaller if the cap is small
    frame = min(FRAME_TOKENS, int(cap * rag.FRAME_SHARE))
    summary = rag.find_summary(text, estimate, min(rag.SUMMARY_MAX_TOKENS, frame))
    kind, label = "rag+summary", "Summary section"
    if not summary:
        summary = rag.find_summary(text, estimate, min(rag.INTRO_MAX_TOKENS, frame), rag.INTRO_HEADINGS)
        kind, label = ("rag+intro", "Introduction") if summary else ("rag", "")
    used = estimate(summary) if summary else 0
    chosen: set[int] = set()
    limit = max(frame, used + MIN_BEGINNING)
    for index, size in enumerate(sizes):
        if noise[index]:
            continue
        if used + size > limit:
            break
        chosen.add(index)
        used += size

    sent = sum(sizes[i] for i in best if i in chosen)
    for index in sorted(best, key=lambda i: (-best[i], i)):  # most relevant first
        if index in chosen or used + sizes[index] > cap:
            continue
        chosen.add(index)
        used += sizes[index]
        sent += sizes[index]

    parts: list[str] = [f"[{label} of the document]", summary, "[Passages from the document]"] if summary else []
    previous = -1
    for index in sorted(chosen):
        if previous >= 0 and index != previous + 1:
            parts.append(rag.GAP)
        parts.append(chunks[index])
        previous = index
    return "\n".join(parts), {"kind": kind, "relevant": relevant, "sent": sent, "dropped": relevant - sent}


def beginning(text: str, cap: int, estimate) -> str:
    """The first ``cap`` tokens of the text."""
    if estimate(text) <= cap:
        return text
    low, high = 0, len(text)
    while low < high:
        middle = (low + high + 1) // 2
        low, high = (middle, high) if estimate(text[:middle]) <= cap else (low, middle - 1)
    return text[:low]


def source_builder(baseline, use_rag: bool):
    """(fl, full source, cap, retriever) -> source with this run's text and tracking in ``source["track"]``."""

    def build(fl, source: dict, full_text: str, cap: int, retriever) -> dict:
        source = dict(source)
        tokens = fl.estimate_tokens(full_text)
        if use_rag:
            context, report = relevant_context(baseline.rag, full_text, cap, fl.estimate_tokens, retriever)
            if not context.strip():
                raise RuntimeError("RAG selected no passage")
            source["text"] = context
            source["excerpted"] = "rag+full" if report["kind"] == "full" else report["kind"]
            track = {"relevant_tokens": report["relevant"], "relevant_sent_tokens": report["sent"],
                     "document_cut": report["dropped"]}
        else:
            source["text"] = beginning(full_text, cap, fl.estimate_tokens)
            source["excerpted"] = "beginning" if tokens > cap else ""
            track = {"relevant_tokens": "", "relevant_sent_tokens": "", "document_cut": max(0, tokens - cap)}
        source["track"] = track
        return source

    return build


def strict_call(fl, stats: dict, schema=None, num_predict: int | None = None):
    """Replacement for fl.call_model that never truncates the prompt; results in ``stats``."""

    def call(host, model, instructions, user_prompt, num_ctx, temperature) -> str:
        predict = num_predict or fl.OLLAMA_NUM_PREDICT
        response = fl.requests.post(
            f"{host}/api/chat",
            json={"model": model, "stream": False, "format": schema or "json", "keep_alive": fl.OLLAMA_KEEP_ALIVE,
                  "truncate": False, "shift": False,
                  "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": user_prompt}],
                  "options": {"temperature": temperature, "seed": fl.OLLAMA_SEED, "num_ctx": num_ctx,
                              "num_predict": predict}},
            timeout=3 * fl.OLLAMA_CHAT_TIMEOUT)
        if response.status_code == 400:
            match = _OVERFLOW.search(response.text)
            if match:
                stats["overflow"] = (int(match.group(1)), int(match.group(2)))
                raise ContextOverflow(response.text[:200])
        response.raise_for_status()
        body = response.json()
        prompt_tokens = int(body.get("prompt_eval_count") or 0)
        stats["prompt_tokens"] = max(stats.get("prompt_tokens", 0), prompt_tokens)
        if body.get("done_reason") == "length" and int(body.get("eval_count") or 0) < predict:
            stats["overflow"] = (prompt_tokens + predict, num_ctx)  # the answer ran out of space
            raise ContextOverflow("no space left for the answer")
        content = body.get("message", {}).get("content", "")
        if not content:
            raise RuntimeError("empty model response")
        return content

    return call


def track(real_code_one, rebuild, stats: dict):
    """code_one that shortens the text on overflow and adds the tracking columns.

    ``rebuild(source, cap)`` returns the source with less text. ``stats`` is filled by ``strict_call``.
    """

    def code_one(fl, policy, source, instructions, allowed, args, num_ctx, schema):
        shortened = False
        for _ in range(MAX_SHRINK_STEPS):
            stats.clear()
            row = real_code_one(fl, policy, source, instructions, allowed, args, num_ctx, schema)
            if "overflow" not in stats:
                break
            needed, available = stats["overflow"]
            now = fl.estimate_tokens(source["text"])
            per_estimate = max(1.0, needed / max(1, now + fl.estimate_tokens(instructions)))
            cut = int((needed + fl.OLLAMA_NUM_PREDICT - available) / per_estimate * SHRINK_MARGIN) + 100
            if now - cut < 500:
                break
            source, shortened = rebuild(source, now - cut), True
        tracked = source.get("track", {})
        reasons = []
        if shortened or "overflow" in stats:
            reasons.append("context window exceeded, text shortened")
        if tracked.get("relevant_tokens") != "" and tracked.get("document_cut"):
            reasons.append("relevant chunks dropped")
        row.update({**tracked, "prompt_tokens": stats.get("prompt_tokens", ""),
                    "limit_exceeded": "yes" if reasons else "no", "limit_reason": "; ".join(reasons)})
        return row

    return code_one
