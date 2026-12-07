"""The updated, LLM-oriented codebook (Elina, December 2026) as prompt text.

``src/resources/codebook_llm_v0.3.docx`` ("CDR policy classification codebook - Standalone LLM
coding protocol, Draft v0.3") has explicit definitions, decision rules (VC1-VC5), consistency
checks (C1-C7) and worked examples, for example for NDCs and demand-side policies.

``codebook_text`` reads it in document order (headings, paragraphs, tables as "a | b | c" rows)
and leaves out the parts that ask for a different output than our JSON record: the evidence
standard and machine-readable output (source URLs, quotations, evidence status per code) and the
full output schema (our JSON keys are listed at the end of the prompt instead). Everything that
says how to code stays in.

Read with the standard library only, like the first loop reads the original codebook.
"""

from __future__ import annotations

import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
CODEBOOK_V3 = REPO_ROOT / "src" / "resources" / "codebook_llm_v0.3.docx"
NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Sections (by heading) that describe an output we do not produce; skipped up to the next heading
# of the same or a higher level.
SKIP_SECTIONS = {
    "Evidence standard",
    "Machine-readable output and missing values",
    "8. Complete output schema",
    "Source basis and status",
}
# Kept although they sit under "8. Complete output schema": the permitted labels.
KEEP_UNDER_SKIPPED = {"Permitted method labels", "Permitted units", "Compliance market categories",
                      "Scope of inclusion"}

FIELD_NAME_NOTE = (
    "Field names: the codebook's ETS_market_type, ETS_upper_bound and ETS_upper_bound_unit are the JSON keys "
    "compliance_market_type, compliance_upper_bound and compliance_upper_bound_unit. Return only the JSON keys "
    "listed at the end, with no separate evidence records or quotations; put short evidence notes, flags for "
    "expert review and unresolved issues in Comments. Empty string means null."
)


def _text(node) -> str:
    return "".join(t.text or "" for t in node.iter(f"{NS}t")).strip()


def _heading_level(paragraph) -> int:
    style = paragraph.find(f"{NS}pPr/{NS}pStyle")
    value = style.get(f"{NS}val", "") if style is not None else ""
    if value.lower().startswith("heading"):
        digits = "".join(ch for ch in value if ch.isdigit())
        return int(digits or 1)
    return 0


def codebook_text(path: Path = CODEBOOK_V3) -> str:
    """The codebook's coding guidance as plain text, in document order."""
    with zipfile.ZipFile(path) as archive:
        body = ET.fromstring(archive.read("word/document.xml")).find(f"{NS}body")
    lines: list[str] = []
    skip_level = 0  # >0 while inside a skipped section of that heading level
    for child in list(body):
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            text = _text(child)
            if not text:
                continue
            level = _heading_level(child)
            if level:
                if skip_level and level <= skip_level:
                    skip_level = 0
                if text in KEEP_UNDER_SKIPPED:
                    skip_level = 0
                elif text in SKIP_SECTIONS:
                    skip_level = level
                    continue
                if not skip_level:
                    lines += ["", ("#" * level) + " " + text]
                continue
            if not skip_level:
                lines.append(text)
        elif tag == "tbl" and not skip_level:
            for row in child.findall(f"{NS}tr"):
                cells = [" / ".join(_text(p) for p in cell.findall(f"{NS}p") if _text(p))
                         for cell in row.findall(f"{NS}tc")]
                lines.append(" | ".join(cells))
            lines.append("")
    return "\n".join(lines).strip()
