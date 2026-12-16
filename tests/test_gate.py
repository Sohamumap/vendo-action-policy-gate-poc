from gate import classify, review, summary
P = {"users": {"u": {"systems": ["crm", "gmail"], "max_kind": "external"}, "r": {"systems": ["crm"], "max_kind": "read"}},
     "always_approve": ["destructive"], "blocked_systems": ["payroll"]}

def run(user, *actions):
    return review({"steps": [{"action": a} for a in actions]}, user, P)

def test_classify():
    assert classify({"action": "crm.search"}) == "read"
    assert classify({"action": "gmail.send"}) == "external"
    assert classify({"action": "crm.update", "count": 51}) == "destructive"
    assert classify({"action": "crm.frobnicate"}) == "destructive"

def test_reads_run():
    assert summary(run("u", "crm.get", "crm.list")) == "approved"

def test_destructive_paused():
    assert summary(run("u", "crm.delete")) == "paused for approval"

def test_permission_limits():
    assert run("r", "crm.update")[0]["verdict"] == "needs_approval"
    assert run("r", "gmail.get")[0]["verdict"] == "block"

def test_blocked_system():
    assert summary(run("u", "payroll.pay")) == "blocked"
