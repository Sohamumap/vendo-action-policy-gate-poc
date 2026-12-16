import json
from gate import review, summary, load_policy
policy = load_policy("data/policy.json")
for a in json.load(open("data/automations.json")):
    res = review(a, a["user"], policy)
    print(f"{a['name']} ({a['user']}): {summary(res).upper()}")
    for r in res:
        print(f"   {r['step']}. {r['action']:14} {r['kind']:11} {r['verdict']:15} {r['why']}")
