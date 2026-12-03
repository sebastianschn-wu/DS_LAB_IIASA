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
