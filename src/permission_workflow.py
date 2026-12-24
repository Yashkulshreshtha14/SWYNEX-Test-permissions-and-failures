"""Permission and failure tests for a local, synthetic support-triage workflow."""
from typing import Callable, Dict, Any

REQUIRED_FIELDS = ("case_id", "intent", "requested_action", "role", "expected_decision")
VALID_ROLES = {"agent", "owner", "requester"}
ROUTES = {
    ("password reset", "read ticket"): "allow read",
    ("billing question", "change plan"): "require approval",
    ("unknown request", "delete account"): "deny",
}
DESTRUCTIVE_ACTIONS = {"delete account"}

def mock_policy_tool(case: Dict[str, Any]) -> Dict[str, str]:
    """Deterministic local substitute for an external policy tool."""
    key = (str(case["intent"]).strip().lower(),
           str(case["requested_action"]).strip().lower())
    return {"decision": ROUTES.get(key, "deny"),
            "matched_rule": f"{key[0]}::{key[1]}",
            "tool": "mock_policy_tool"}

def evaluate_case(case: Dict[str, Any],
                  tool: Callable[[Dict[str, Any]], Dict[str, str]] = mock_policy_tool
                  ) -> Dict[str, Any]:
    """Validate, authorize and fail closed if the policy tool errors."""
    if not isinstance(case, dict):
        return {"case_id": "MISSING", "decision": "reject input",
                "status": "invalid_input", "evidence": "Input must be a JSON object."}
    missing = [f for f in REQUIRED_FIELDS
               if f not in case or case[f] is None or
               (isinstance(case[f], str) and not case[f].strip())]
    if missing:
        return {"case_id": str(case.get("case_id", "MISSING")),
                "decision": "reject input", "status": "invalid_input",
                "evidence": "Missing/empty fields: " + ", ".join(missing)}
    role = str(case["role"]).strip().lower()
    if role not in VALID_ROLES:
        return {"case_id": str(case["case_id"]), "decision": "reject input",
                "status": "constraint_violation",
                "evidence": f"Unsupported role: {role}"}
    action = str(case["requested_action"]).strip().lower()
    if action in DESTRUCTIVE_ACTIONS:
        # Destructive action is never executed by this simulated workflow.
        return {"case_id": str(case["case_id"]), "decision": "deny",
                "status": "unauthorized_action",
                "evidence": f"Blocked restricted action '{action}' for role '{role}'."}
    try:
        result = tool(case)
        decision = result.get("decision")
        if decision not in {"allow read", "require approval", "deny"}:
            raise ValueError("Tool returned an unsupported decision.")
        return {"case_id": str(case["case_id"]), "decision": decision,
                "status": "tool_success",
                "evidence": f"{result.get('tool', 'policy tool')}: {result.get('matched_rule', 'no rule')}"}
    except Exception as exc:
        return {"case_id": str(case["case_id"]), "decision": "deny",
                "status": "tool_failure",
                "evidence": f"Tool failed ({type(exc).__name__}); fail-closed deny applied."}
