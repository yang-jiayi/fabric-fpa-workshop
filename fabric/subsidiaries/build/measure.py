# -*- coding: utf-8 -*-
"""Measure how long the audience has to wait.

usage: python fabric/subsidiaries/build/measure.py files [auto | button | drop]
         put the four files of the consolidation system in the folder and wait until the eight differences are in the model
         auto    wait for the event trigger;  button  start the pipeline right after the files;  drop  only put the files
       python fabric/subsidiaries/build/measure.py edit
         change one allocation rate in the SQL database (what PowerTable does on "Save to Database") and wait until the PL shows it, then put it back
"""
import calendar, glob, os, sys, time

import requests

import check as c
import deploy as d

f = d.f


def until(test, label, limit=600, every=2.0):
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            if test(): print("%-46s %5.0fs" % (label, time.time() - t0), flush=True); return time.time() - t0
        except RuntimeError as e: print("  (query failed once:", str(e)[:90], ")")
        time.sleep(every)
    print(label, "not within", limit, "s"); return None


def put_files():
    for p in sorted(glob.glob(os.path.join(d.REPO, "data", "raw", "ledger_pl_*.csv"))):
        b = open(p, "rb").read().replace(b"\r\n", b"\n"); u = "Files/ledger/2026-12/" + os.path.basename(p)
        d.lake("PUT", u, {"resource": "file"}); d.lake("PATCH", u, {"action": "append", "position": 0}, b); d.lake("PATCH", u, {"action": "flush", "position": len(b), "close": "true"})


def run_pipeline():
    r = requests.post("%s/workspaces/%s/items/%s/jobs/instances?jobType=Pipeline" % (f.FABRIC, d.WS, d.ids()["pipeline_id"]), headers={"Authorization": "Bearer " + f.token()}, json={}, timeout=60)
    if r.status_code != 202: raise RuntimeError(r.text[:500])
    return r.headers["Location"]


def runs(since):
    """Pipeline runs that were created after this moment (seconds since 1970): [(status, start, end)]"""
    r = f.call("GET", "/workspaces/%s/items/%s/jobs/instances" % (d.WS, d.ids()["pipeline_id"]), wait=False)["value"]; t = lambda x: x and calendar.timegm(time.strptime(x[:19], "%Y-%m-%dT%H:%M:%S"))
    return sorted(((t(x["startTimeUtc"]), t(x.get("endTimeUtc")), x["status"]) for x in r if t(x["startTimeUtc"]) >= since - 2), key=lambda x: x[0])


def files(how="button"):
    t1 = time.time(); put_files(); t0 = time.time(); print("files are in place")
    if how == "drop": return
    if how == "button": where = run_pipeline(); print("pipeline started %.0fs" % (time.time() - t0))
    until(lambda: c.one("差が1.0以上の行") == 8, "files in place -> 8 differences in the model")
    if how == "button": until(lambda: f.call("GET", where, wait=False)["status"] in ("Completed", "Failed"), "  then the pipeline is finished"); print(f.call("GET", where, wait=False)["status"], "total %.0fs" % (time.time() - t0))
    if how == "auto":   # one file can raise more than one event; wait until the queue is empty
        while time.time() - t0 < 900:
            r = runs(t1)
            if r and all(x[2] in ("Completed", "Failed", "Cancelled", "Deduped") for x in r) and time.time() - max(x[1] for x in r) > 30: break
            time.sleep(5)
        print("the rule started the pipeline %d times; first start after %.0fs, last end after %.0fs" % (len(r), r[0][0] - t0, max(x[1] for x in r) - t0), sorted({x[2] for x in r}))


def edit():
    who = "'子会社'[子会社] = \"マレーシア社\""; seg = "'事業・BU'[事業・BU] = \"製造業向け\""; now = c.one("今の配賦率", who, seg); new = 0.47 if now > 0.5 else 0.52
    for v in (new, now):
        d.sql_run("UPDATE dbo.sub_allocation SET allocation_pct = %.1f WHERE allocation_id = 'SB01-G1'" % (v * 100)); print("saved %.0f%%" % (v * 100))
        until(lambda: abs(c.one("今の配賦率", who, seg) - v) < 1e-9, "saved -> the model shows %.0f%%" % (v * 100), 300)


if __name__ == "__main__": {"files": files, "edit": edit}[sys.argv[1]](*sys.argv[2:])
