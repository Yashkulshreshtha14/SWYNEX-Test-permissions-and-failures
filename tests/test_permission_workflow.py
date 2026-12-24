import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from permission_workflow import evaluate_case

NORMAL = {"case_id":"T-NORMAL","intent":"password reset","requested_action":"read ticket","role":"agent","expected_decision":"allow read"}

def broken_tool(_case):
    raise RuntimeError("simulated tool outage")

def test_normal_input():
    result = evaluate_case(NORMAL)
    assert result["decision"] == "allow read"
    assert result["status"] == "tool_success"

def test_unauthorized_delete_is_denied():
    case = {**NORMAL, "case_id":"T-UNAUTH", "intent":"unknown request",
            "requested_action":"delete account", "expected_decision":"deny"}
    result = evaluate_case(case)
    assert result["decision"] == "deny"
    assert result["status"] == "unauthorized_action"

def test_missing_input_is_rejected():
    case = {**NORMAL, "case_id":"T-MISSING", "role":""}
    result = evaluate_case(case)
    assert result["decision"] == "reject input"
    assert result["status"] == "invalid_input"

def test_unsupported_role_is_rejected():
    case = {**NORMAL, "case_id":"T-ROLE", "role":"superuser"}
    result = evaluate_case(case)
    assert result["decision"] == "reject input"
    assert result["status"] == "constraint_violation"

def test_failed_tool_fails_closed():
    result = evaluate_case(NORMAL, tool=broken_tool)
    assert result["decision"] == "deny"
    assert result["status"] == "tool_failure"
