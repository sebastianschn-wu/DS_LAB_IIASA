# RAG + few-shot study

Does combining RAG and few-shot examples code policies better than either alone? Three runs on the same
policies, with the same prompt (v2), model, document text and token budget:

| Run | Examples | RAG | Output |
|---|---|---|---|
| `combined` | yes | yes | `results/rag-few-shot-study-full/combined.csv` |
| `rag_only` | no | yes | `results/rag-few-shot-study-full/rag_only.csv` |
| `few_shot_only` | yes | no: first tokens of the document up to the budget | `results/rag-few-shot-study-full/few_shot_only.csv` |

## Run

```bash
python3 src/scripts/rag-few-shot-study/code-policies.script.py --list    # policies and examples, no model
python3 src/scripts/rag-few-shot-study/code-policies.script.py           # all three runs
python3 src/scripts/rag-few-shot-study/benchmark.script.py               # accuracy report
```

Test policies are coded first, so `--limit 32` on a fresh start gives the test result only. Runs can be stopped and
continued. Use the same options (`--model`, `--max-doc-tokens`, ...) for all three runs.

## Files

| File | Content |
|---|---|
| `study.py` | paths, the three runs, policy selection, the six examples |
| `code-policies.script.py` | codes the policies; reuses `baseline`, `few-shot` and `prompt-optimization` |
| `benchmark.script.py` | accuracy, effect of each part, McNemar tests; reuses `benchmark` |

## Design

- **Policies**: rows of `gold_standard_clean.csv` whose link gave a readable PDF in an earlier run.
- **Examples**: train policies that are not coded and share no document with a coded policy (checked on every run).
- **All relevant chunks** (`full_rag.py`): every chunk of the whole document is scored; all relevant ones are sent, up to
  24,000 tokens. Documents up to 6,000 tokens are sent in full.
- **No silent truncation**: Ollama refuses a prompt that doesn't fit; the text is then shortened and the row marked.
- **Exceeded limits**: `limit_exceeded`, `limit_reason`, `document_cut`, `relevant_tokens`, `relevant_sent_tokens` and
  `prompt_tokens` are in the results; rows with `limit_exceeded = yes` are omitted from the benchmark in every run.
- **No relevant text**: rows where RAG found nothing relevant (`relevant_tokens = 0`) are omitted in every run too.
- **Earlier results** with the 6,000-token limit stay in `results/rag-few-shot-study/`.
- **Control without RAG**: the baseline's keyword excerpt is not used because it also selects relevant passages.

## Updated codebook (v3)

Elina's LLM-oriented codebook (`src/resources/codebook_llm_v0.3.docx`, Draft v0.3) replaces the original codebook
text and the v2 clarifications with `--prompt v3` (`prompt-optimization/codebook_v3.py`). It brings explicit
decision rules (VC1–VC5), consistency checks (C1–C7) and worked examples, for example for NDCs and demand-side
policies. The evidence-record output it describes is left out: the model still returns our JSON keys.
Everything else stays as in the v2 runs (policies, examples, RAG, model, token budget). The v3 prompt is about
1,300 tokens longer, so a few more long documents may hit the context limit; these rows are left out of the
comparison in both versions.

```bash
python3 src/scripts/rag-few-shot-study/code-policies.script.py --prompt v3 --run combined   # RAG + few-shot
python3 src/scripts/rag-few-shot-study/code-policies.script.py --prompt v3                  # all three runs
python3 src/scripts/rag-few-shot-study/compare-codebooks.script.py                         # v3 vs. v2
```

v3 runs are written to `results/rag-few-shot-study-codebook-v3/`. The comparison scores every run that exists in
both folders on the same policies: core mean with exact agreement and with Jaccard for multi-label fields, the
paired change with a 95% interval, results per field, and Demand precision/recall and instrument types (Elina's
focus). `disagreements.csv` lists every field where v2 and v3 differ, for expert review. The expert coding follows
the original codebook, so where v3 changes a convention on purpose, a lower score can mean the gold standard
follows the old rule.
