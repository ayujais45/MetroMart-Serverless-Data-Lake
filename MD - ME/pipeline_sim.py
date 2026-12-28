"""Local simulation of Mission D logic (no AWS needed). Run: python pipeline_sim.py"""
import hashlib, json
from datetime import date, timedelta

LOOKBACK_DAYS = 7

class Store:
    def __init__(self):
        self.raw, self.ledger, self.curated, self.runs = {}, {}, {}, []

def totals(s):
    t = {}
    for r in s.curated.values():
        t[r["order_date"]] = t.get(r["order_date"], 0) + r["amount"]
    return dict(sorted(t.items()))

def land(s, rows):
    bid = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:12]
    s.raw.setdefault(bid, rows)                       # immutable raw object
    s.ledger.setdefault(bid, "RAW_LANDED")
    return bid

def run(s, rows, as_of, label, fail=False, force=False, backfill=False):
    bid = land(s, rows)
    log = dict(run=label, batch=bid, status="RUNNING", source=len(rows),
               output=0, rejected=0, unchanged=0, error="")
    s.runs.append(log)
    if s.ledger[bid] == "SUCCEEDED" and not (force or backfill):
        log.update(status="SKIPPED", unchanged=len(rows)); return log
    try:
        staged, rejected = dict(s.curated), 0         # work on a copy
        for r in s.raw[bid]:
            age = (as_of - date.fromisoformat(r["order_date"])).days
            if r["amount"] < 0 or (age > LOOKBACK_DAYS and not backfill):
                rejected += 1; continue
            old = staged.get(r["order_id"])
            if old is None or r["version"] > old["version"]:
                staged[r["order_id"]] = r; log["output"] += 1
            else:
                log["unchanged"] += 1
        if fail:
            raise RuntimeError("Injected failure before curated commit")
        s.curated = staged                            # single atomic commit
        s.ledger[bid] = "SUCCEEDED"
        log.update(status="SUCCEEDED", rejected=rejected)
    except RuntimeError as e:
        s.ledger[bid] = "FAILED"
        log.update(status="FAILED", output=0, unchanged=0, error=str(e))
    return log

def o(i, d, amt, v=1):
    return dict(order_id=i, order_date=d, amount=amt, version=v)

B1 = [o("O1","2026-12-20",100), o("O2","2026-12-20",250), o("O3","2026-12-21",300),
      o("O3","2026-12-21",300), o("O4","2026-12-21",-5)]
B2 = [o("O5","2026-12-22",400), o("O1","2026-12-20",120,2), o("O6","2026-12-01",500)]

if __name__ == "__main__":
    s, snap = Store(), []
    d1, d2 = date(2026,12,22), date(2026,12,23)
    def step(name, *a, **k):
        log = run(s, *a, label=name, **k)
        snap.append(dict(log, grand=sum(totals(s).values()), totals=totals(s)))
    step("R1 first load", B1, d1)
    step("R2 replay B1", B1, d1)
    step("R3 forced replay B1", B1, d1, force=True)
    step("R4 B2 crash", B2, d2, fail=True)
    step("R5 B2 restart", B2, d2)
    step("R6 replay B2", B2, d2)
    step("R7 approved backfill", B2, d2, backfill=True)
    g = [x["grand"] for x in snap]
    assert g[0] == g[1] == g[2] == g[3] and g[4] == g[5] and g[6] == g[5] + 500
    for x in snap: print(json.dumps(x))
    json.dump(snap, open("sim_results.json","w"))
    print("ALL ASSERTIONS PASSED")
