# -*- coding: utf-8 -*-
"""Create or update the semantic model, refresh it, and compare its numbers with data/scene.json.

usage: python deploy_model.py            # definition, refresh, check
       python deploy_model.py --check    # check only

Mail addresses of the demo accounts are read from %LOCALAPPDATA%\\sample-fabric-build\\users.csv (columns: placeholder,address),
which is outside this repository. Without the file the placeholders stay, and nobody is matched by the role 担当者.
"""
import base64, csv, json, os, re, sys, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, "fabric", "tools"))
import fabapi as fa

NAME = "sm_sample_cost_plan"; SUB = "02_データと処理"; USERS = os.path.join(os.path.dirname(fa.RECORD), "users.csv")


def files():
    d = os.path.join(HERE, "model"); out = {}
    for p, _, fs in os.walk(d):
        for f in fs: k = os.path.relpath(os.path.join(p, f), d).replace("\\", "/"); out[k] = open(os.path.join(p, f), encoding="utf-8").read()
    if os.path.exists(USERS):
        real = {r["placeholder"]: r["address"] for r in csv.DictReader(open(USERS, encoding="utf-8-sig"))}; k = "definition/tables/users.tmdl"
        b = re.search(r'FromText\("([^"]+)"', out[k]).group(1); rows = [[real.get(r[0], r[0])] + r[1:] for r in json.loads(zlib.decompress(base64.b64decode(b), -15))]
        z = zlib.compressobj(9, zlib.DEFLATED, -15); out[k] = out[k].replace(b, base64.b64encode(z.compress(json.dumps(rows, ensure_ascii=False).encode()) + z.flush()).decode()); print("addresses filled in:", sum(r[0] in real.values() for r in rows))
    return out


def deploy():
    fa.make_folder(SUB); m = fa.create(NAME, "SemanticModel", files(), sub=(SUB,)); print("model:", m["id"]); t = time.time()
    fa.call("POST", "/groups/%s/datasets/%s/refreshes" % (fa.WORKSPACE, m["id"]), {"type": "full"}, kind="powerbi", wait=False)
    while True:
        time.sleep(5); r = fa.call("GET", "/groups/%s/datasets/%s/refreshes?$top=1" % (fa.WORKSPACE, m["id"]), kind="powerbi")["value"][0]
        if r["status"] not in ("Unknown", "InProgress", "NotStarted"): break
    print("refresh:", r["status"], "%.0f s" % (time.time() - t), r.get("serviceExceptionJson") or ""); assert r["status"] == "Completed"


def check():
    S = json.load(open(os.path.join(ROOT, "data", "scene.json"), encoding="utf-8")); m = fa.find(NAME, "SemanticModel")["id"]; ok = 0

    def eq(label, got, want, tol=.051):
        nonlocal ok; good = abs((got or 0) - want) <= tol; ok += good; print("OK " if good else "NG ", label, round(got or 0, 3), "/", want); assert good, label
    one = lambda e, *f: list(fa.dax(m, "EVALUATE ROW ( \"v\", CALCULATE ( %s ) )" % ", ".join((e,) + f))[0].values())[0]
    FY, HQ, BU = "'日付'[年度] = \"FY27\"", "'組織'[区分] = \"間接\"", "'組織'[区分] = \"直接\""; st = S["step"]
    eq("明細の件数", one("[明細の件数]"), S["size"]["lines"], 0)
    eq("間接部門 予算", one("[費用の予算]", FY, HQ), -st["予算"]["hq"]); eq("間接部門 前回", one("[費用の前回の見込み]", FY, HQ), -st["前回"]["hq"]); eq("間接部門 今回", one("[費用の今回の見込み]", FY, HQ), -st["間接部門の入力"]["hq"])
    eq("直接部門 予算", one("[費用の予算]", FY, BU), -st["予算"]["bu"]); eq("直接部門 前回", one("[費用の前回の見込み]", FY, BU), -st["前回"]["bu"])
    for l, k in (("予算", "予算"), ("前回の見込み", "前回")): eq("全社 " + l, one("[利益の%s]" % l, FY), st[k]["total"], .5); eq("子会社 " + l, one("[利益の%s]" % l, FY, "'組織'[区分] = \"子会社\""), st[k]["sub"], .5); eq("拠点 " + l, one("[利益の%s]" % l, FY, "'組織'[区分] = \"拠点\""), st[k]["site"], .5)
    for r in S["mgmt_list"]: o = "'組織'[組織コード] = \"%s\"" % r[0]; eq(r[1] + " 予算", one("[費用の予算]", FY, o), r[2]); eq(r[1] + " 前回", one("[費用の前回の見込み]", FY, o), r[3])
    for o, rows in S["hq_screen"].items():
        for r in rows: eq("画面 %s %s" % (o, r[0]), one("[費用の今回の見込み]", FY, "'組織'[組織コード] = \"%s\"" % o, "'科目'[科目グループ] = \"%s\"" % r[0]), r[6], .06)
    B = S["budget28"]
    for l, k in (("今年度の着地", "landing"), ("目標", "target"), ("1st", "first"), ("2nd", "second"), ("Final", "final")):
        eq("来年度 " + l, one("[来年度_%s]" % l), B[k])
        for r in B["sites"]: eq("来年度 %s %s" % (r["name"], l), one("[来年度_%s]" % l, "'組織'[組織] = \"%s\"" % r["name"]), r[k])
    eq("間接部門 案2を反映（12月の締めの前）", one("[間接費用_最後]", FY), -st["間接部門の入力"]["hq"] - 3.1 * S["hires_moved"], .5); eq("全社 拠点の入力後", one("[利益の今回の見込み]", FY), st["拠点の入力"]["total"], .5)
    for case, k, s in (("基準案", "今回", "拠点の入力"), ("案1", "案1", "案1"), ("案2", "案2", "案2")):
        v = lambda item: one("[案の値]", "'案'[案] = \"%s\"" % case, "'案'[項目] = \"%s\"" % item); g = S["kansai"][k]
        for item, want in (("1月の稼働率（％）", 100 * g["util"][0]), ("3月の要員数（人）", g["heads"][2]), ("1〜3月の中途採用（人）", sum(g["hires"])), ("売上", g["sales"]), ("人件費", g["labor"]), ("外注費、プロジェクト経費", g["other"]), ("関西支社の利益", g["profit"]), ("今年度に減る採用費（採用部門）", 43 if k == "案2" else 0), ("全社の営業利益", st[s]["total"])): eq("%s %s" % (case, item), v(item), want, .55)
    print(ok, "checks passed")


if __name__ == "__main__":
    if "--check" not in sys.argv: deploy()
    check()
