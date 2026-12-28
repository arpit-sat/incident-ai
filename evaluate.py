"""Synthetic routing evaluation. Not a real-model quality benchmark."""
from incident_ai import assist, OfflineProvider
import json
from pathlib import Path
cases = json.loads(Path(__file__).with_name("eval_cases.json").read_text())
outputs=[]
for case in cases:
    result=assist(case["tenant"],case["incident"],OfflineProvider())
    passed=result.action==case["expected"]
    outputs.append({"case":case["id"],"expected":case["expected"],"actual":result.action,"passed":passed})
report={"provider":"offline deterministic stub; no model evaluated","cases":len(cases),"passed":sum(r["passed"] for r in outputs),"results":outputs}
print(json.dumps(report,indent=2))
raise SystemExit(0 if report["passed"]==len(cases) else 1)
