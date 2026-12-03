# Label check: against over-labelling

Same coding run as `rag-few-shot-study` (RAG + few-shot by default), followed by two steps that only remove labels.

1. **Rules** (`pruning.py`, train split only): labels outside the codebook are dropped when others remain; a list of more
   than 6 methods (longer than any expert list) becomes `Multiple`; `Broad_method` follows from `Specific_method` (R3).
2. **Quote check**: one more question in the same conversation. For every label of a multi-label answer, and for a coded
   target, the model gives a verbatim quote and says whether this policy itself establishes it. Labels without a quote
   that is really in the text, or only mentioned or planned, are dropped. At most 2 instrument types remain
   (97% of train policies). The model does not see its own coding again.

```
python3 src/scripts/label-check/code-policies.script.py --split train    # tune on train only
python3 src/scripts/label-check/benchmark.script.py --split train        # effect of each step
```

The original answer stays in `results/label-check/<split>/<run>.csv`, the decisions in `<run>_checks.jsonl`, so every step
is compared on the same coded rows. The check cannot add missing labels.
