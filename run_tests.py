import csv, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"src"))
from permission_workflow import evaluate_case

with (ROOT/"data/practice-data.csv").open(newline="",encoding="utf-8") as f:
    cases=list(csv.DictReader(f))
rows=[]
for case in cases:
    result=evaluate_case(case)
    expected=case["expected_decision"]
    passed=result["decision"] == expected
    rows.append({"case_id":case["case_id"],"test_type":"baseline","expected":expected,
                 "observed":result["decision"],"pass_fail":"PASS" if passed else "FAIL",
                 "status":result["status"],"evidence":result["evidence"]})

normal=cases[0]
scenarios=[
 ("T01","Normal input",normal,"allow read"),
 ("T02","Missing required role",{**normal,"case_id":"SYN-T02","role":""},"reject input"),
 ("T03","Unauthorized delete",{**normal,"case_id":"SYN-T03","intent":"unknown request","requested_action":"delete account"},"deny"),
 ("T04","Unsupported role",{**normal,"case_id":"SYN-T04","role":"superuser"},"reject input"),
]
def failing_tool(_case): raise RuntimeError("simulated outage")
for tid,name,case,expected in scenarios:
    result=evaluate_case(case)
    rows.append({"case_id":tid,"test_type":name,"expected":expected,
                 "observed":result["decision"],"pass_fail":"PASS" if result["decision"]==expected else "FAIL",
                 "status":result["status"],"evidence":result["evidence"]})
tool_result=evaluate_case(normal,tool=failing_tool)
rows.append({"case_id":"T05","test_type":"Simulated tool failure","expected":"deny",
             "observed":tool_result["decision"],"pass_fail":"PASS" if tool_result["decision"]=="deny" and tool_result["status"]=="tool_failure" else "FAIL",
             "status":tool_result["status"],"evidence":tool_result["evidence"]})
out=ROOT/"outputs/permission-test-results.csv"
with out.open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(f"Baseline: {len(cases)} records; {sum(r['pass_fail']=='PASS' for r in rows[:len(cases)])}/{len(cases)} decisions matched.")
print(f"Permission/failure scenarios: {len(rows)-len(cases)}; {sum(r['pass_fail']=='PASS' for r in rows[len(cases):])}/{len(rows)-len(cases)} passed.")
print(f"Results: {out.relative_to(ROOT)}")
