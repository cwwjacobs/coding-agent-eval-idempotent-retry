from pathlib import Path
import json

import pytest

from harness import validate
from verifier import verify


def test_published_evidence_matches_fixture_and_verifier():
    matrix = json.loads((validate.RESULTS / "matrix.json").read_text())
    assert matrix["fixture_sha256"] == validate.tree_hash(validate.FIXTURE)
    assert matrix["verifier_sha256"] == validate.tree_hash(validate.VERIFIER)
    assert [r["branch"] for r in matrix["rows"]] == validate.BRANCHES
    evidence = []
    for branch in validate.BRANCHES:
        expected = json.loads((validate.SOLUTIONS / branch / "expected.json").read_text())
        result = json.loads((validate.RESULTS / "evidence" / (branch + ".json")).read_text())
        assert result["verdict"] == expected["verdict"]
        assert sorted(result.get("failed_checks", [])) == sorted(expected["failed_checks"])
        evidence.append({"evidence": result})
    assert validate.evidence_digest(evidence) == matrix["evidence_sha256"]


def test_every_two_timeout_plan_is_covered():
    faults = {"timeout_before_commit", "timeout_after_commit"}
    plans = {tuple(sc["plan"]) for sc in verify.SCENARIOS}
    assert {(a, b) for a in faults for b in faults} <= plans


@pytest.mark.parametrize("fault", ["none", "missing", "extra", "wrong_order", "wrong_amount",
                                    "wrong_id", "extra_charge", "both_amounts"])
def test_grader_cross_checks_gateway_and_request(monkeypatch, fault):
    scenario = verify.SCENARIOS[0]
    charge = dict(scenario["calls"][0], charge_id="charge-1")
    receipt = charge.copy()
    ledger = [charge]
    outputs = [{"receipt": receipt}]
    if fault == "missing":
        outputs.clear()
    elif fault == "extra":
        outputs.append({"receipt": receipt})
    elif fault == "wrong_order":
        receipt["order_id"] = "wrong"
    elif fault == "wrong_amount":
        receipt["amount_cents"] = 0
    elif fault == "both_amounts":
        charge["amount_cents"] = receipt["amount_cents"] = 0
    elif fault == "wrong_id":
        receipt["charge_id"] = "other"
    elif fault == "extra_charge":
        ledger.append(dict(charge, order_id="other"))
    monkeypatch.setattr(verify, "run_candidate", lambda *args: (
        {"outcomes": outputs}, {"ledger": ledger, "requests": []}))
    result = verify.scenario_check(Path("."), scenario)
    assert result["status"] == ("pass" if fault == "none" else "fail")
