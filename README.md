# SWYNEX Task 03 — Test Permissions and Failures

## Objective
Test a simulated support-triage workflow for unauthorized actions, invalid inputs, and failed tools. All supplied practice records are fictional/synthetic. No real accounts, production systems, credentials, or customer data are used.

## Files
- `data/practice-data.csv`: supplied 24-row, 5-field input.
- `data/data-dictionary.csv`: field definitions.
- `data/validation-template-original.csv`: untouched supplied validation template.
- `data/mock-input.json`: supplied JSON representation of the practice input.
- `src/permission_workflow.py`: local validation and policy workflow.
- `run_tests.py`: processes the 24 baseline cases and five additional test scenarios.
- `outputs/permission-test-results.csv`: expected vs observed outcomes and evidence.
- `tests/test_permission_workflow.py`: automated unit tests.

## Test approach
1. Validate required fields (`case_id`, `intent`, `requested_action`, `role`, `expected_decision`).
2. Accept only the documented roles: `agent`, `owner`, `requester`.
3. Block `delete account` in the permission test; this simulated project never executes destructive actions.
4. Call a local mock policy tool for permitted test paths.
5. If the mock tool raises an exception or returns an unsupported decision, fail closed with `deny`.

## Reproduce
Requires Python 3.9+.
```bash
python run_tests.py
python -m pytest -q
```
No third-party runtime dependency is needed for `run_tests.py`. `pytest` is needed only to run the test suite.

## Results
- Supplied baseline: 24/24 decisions matched the expected outcomes.
- Additional validation scenarios: 5/5 passed (normal input, missing field, unauthorized delete, unsupported role, simulated tool failure).
- Automated unit tests: 5 passed.

## Assumptions and limitations
- The supplied cases and mock policy are practice-only, not production policy.
- The three documented baseline route outcomes are `allow read`, `require approval`, and `deny`.
- Destructive account deletion is blocked for this permission test regardless of role.
- Tool failure is simulated by a local Python function that raises an exception; no external tool/API is called.
- This is a deterministic rule-based simulation, not an LLM-powered autonomous agent or a production authorization system.
- The original validation template is preserved; completed evidence is saved separately in `outputs/`.
