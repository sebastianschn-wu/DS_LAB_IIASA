import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pruning as p  # noqa: E402

ALLOWED = {"Instrument_type": ["target", "mrv_standard", "public_loan", "Other"],
           "Specific_method": [*p.methods.TERMS, "Multiple"]}
PEAT, FOREST = p.methods.PEAT, p.methods.AFFORESTATION


def row(**values):
    return {"Instrument_type": "target", "Specific_method": FOREST, "Broad_method": "x", "Target_type": "Emissions",
            "Target_year": "2030", "Target_amount": "5", "Target_unit": "%", "Target_binding": "No", **values}


def item(role=p.ESTABLISHES, quote="a quote with 55", found=True):
    return {"role": role, "quote": quote, "found": found}


def test_quote_must_be_in_the_text():
    text = p.normalise("The Government shall re-\nstore 50 hectares of peat.")
    assert p.quote_found("shall restore 50 hectares", text)  # hyphenated at a line break
    assert not p.quote_found("shall restore 60 hectares", text)
    assert p.quote_found("50 hectares of peat", text)
    assert not p.quote_found("", text) and not p.quote_found("peat", text)


def test_copied_method_list_becomes_multiple():
    listed = "; ".join(list(p.methods.TERMS)[:7])
    assert p.apply_rules(row(Specific_method=listed), ALLOWED)["Specific_method"] == "Multiple"
    assert p.apply_rules(row(Specific_method=f"{FOREST}; Carbon farming"), ALLOWED)["Specific_method"] == FOREST


def test_check_only_removes_and_keeps_one_label():
    coded = row(Specific_method=f"{FOREST}; {PEAT}")
    decision = {FOREST: item(), PEAT: item(role="only_mentioned_or_planned"), "target": item()}
    assert p.apply_check(coded, decision, {}, ALLOWED)["Specific_method"] == FOREST
    assert p.apply_check(coded, {FOREST: item(found=False), PEAT: item(found=False), "target": item()}, {}, ALLOWED)["Specific_method"] == "Multiple"
    assert p.apply_check(coded, {}, {}, ALLOWED)["Specific_method"] == f"{FOREST}; {PEAT}"


def test_instruments_main_first_and_capped():
    coded = row(Instrument_type="mrv_standard; public_loan; target")
    decision = {"mrv_standard": item(), "public_loan": item(), "target": item()}
    assert p.apply_check(coded, decision, {"Instrument_type": "public_loan"}, ALLOWED)["Instrument_type"] == "public_loan; mrv_standard"


def test_target_needs_a_number():
    after = p.apply_check(row(), {"target": item(quote="we will reduce emissions")}, {}, ALLOWED)
    assert after["Instrument_type"] == "Other" and after["Target_type"] == "" and after["Target_year"] == ""
    assert p.apply_check(row(), {"target": item()}, {}, ALLOWED)["Target_type"] == "Emissions"
    assert p.apply_check(row(), {"target": item(quote="none")}, {}, ALLOWED, False)["Target_type"] == "Emissions"
