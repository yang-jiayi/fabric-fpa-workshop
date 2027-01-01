# -*- coding: utf-8 -*-
"""Compare what Fabric shows with data/scene.json.

usage: python fabric/subsidiaries/build/check.py [tables] [start | end | shown] [type2] [permissions] [together]
  tables  row counts of the 30 tables in the lakehouse
  start   the model is in the state "start of session 4"
  end     the model is in the state "end of session 4 (= start of session 5)"
  shown   print the figures of the current state without judging them
  type2, permissions, together   trials in the SQL database; the old values are put back
The first four only read. The figures come from the semantic model (DAX), so they are the figures on the report pages.
Right after nb_sample_setup, new values of the SQL database need up to two minutes to reach the model: start and end wait for them (at most WAIT seconds) before they print NG.
"""
import contextlib, functools, io, json, os, sys, time

import deploy as d

f = d.f
SCENE = json.load(open(os.path.join(d.REPO, "data", "scene.json"), encoding="utf-8")) if os.path.exists(os.path.join(d.REPO, "data", "scene.json")) else None
DEC = "'月'[年月] = \"2026-12\""
WAIT = 240
n_ok = n_ng = 0


def ok(label, cond, info=""):
    global n_ok, n_ng
    print("OK " if cond else "NG ", label, "" if cond else info); n_ok += bool(cond); n_ng += not cond; return bool(cond)


def settle(test):
    """Repeat the test while a line is NG, and print only the last result."""
    @functools.wraps(test)
    def run(*a):
        global n_ok, n_ng
        t0, before, n = time.time(), (n_ok, n_ng), 0
        while True:
            (n_ok, n_ng), text, n = before, io.StringIO(), n + 1
            with contextlib.redirect_stdout(text): test(*a)
            good = n_ng == before[1]
            if good or time.time() - t0 > WAIT: break
            time.sleep(10)
        print(text.getvalue(), end="")
        if n > 1: print("--  %.0f秒待って、%s" % (time.time() - t0, "変更の表の値がモデルに届きました" if good else "まだ合わない行があります"))
    return run


def q(dax, model="model_id"):
    """rows as lists of values, in column order"""
    return [list(r.values()) for r in f.dax(d.ids()[model], dax)]


def tables():
    from deltalake import DeltaTable
    want = SCENE["size"]["rows"]; o = {"bearer_token": f.token("onelake"), "use_fabric_endpoint": "true"}; got = {}
    for t in want: got[t] = DeltaTable("abfss://%s@onelake.dfs.fabric.microsoft.com/%s/Tables/dbo/%s" % (d.WS, d.ids()["lakehouse_id"], t), storage_options=o).to_pyarrow_dataset().count_rows()
    ok("%d tables: row counts" % len(want), got == want, {t: (got[t], want[t]) for t in want if got[t] != want[t]})


def recon():
    return q("""EVALUATE
        VAR t = FILTER(SUMMARIZECOLUMNS('子会社'[子会社], '子会社'[並び順], '科目'[科目], '科目'[並び順], "e", [見込み], "r", [連結会計], "d", [差], "w", [理由], "k", [理由の種類]), ABS([d]) >= 0.95)
        RETURN SELECTCOLUMNS(t, "org", '子会社'[子会社], "o", '子会社'[並び順], "acc", '科目'[科目], "a", '科目'[並び順], "e", [e], "r", [r], "d", ROUND([d], 1), "w", [w], "k", [k]) ORDER BY [o], [a]""")


def segment(org, measure):
    r = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('事業・BU'[事業・BU], '事業・BU'[並び順], \"v\", [%s]), \"s\", '事業・BU'[事業・BU], \"n\", '事業・BU'[並び順], \"v\", [v]), '子会社'[子会社] = \"%s\", %s) ORDER BY [n]" % (measure, org, DEC)); return [x[2] for x in r]


def one(measure, *filters):
    return q("EVALUATE ROW(\"v\", CALCULATE([%s]%s))" % (measure, "".join(", " + x for x in filters)))[0][0]


def lines(org):
    r = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('科目'[区分], '科目'[区分の順], \"v\", [PLの金額]), \"g\", '科目'[区分], \"n\", '科目'[区分の順], \"v\", [v]), '子会社'[子会社] = \"%s\", %s) ORDER BY [n]" % (org, DEC)); return {x[0]: x[2] for x in r}


def shown():
    print("説明:", one("照合の説明")); print("届いた", one("届いたファイル"), "照合", one("照合した行"), "差", one("差が1.0以上の行"), "未記入", one("理由が未記入の行"))
    for r in recon(): print("  ", r[0], r[2], r[4], r[5], r[6], r[7], r[8])
    for c in ("マレーシア社", "タイ社", "インドネシア社", "ベトナム社"): print(c, "配賦率", segment(c, "今の配賦率"), "営業利益", segment(c, "営業利益"), "計", one("営業利益", "'子会社'[子会社] = \"%s\"" % c, DEC), "変更前", segment(c, "営業利益（変更前）"))
    print("フィリピン社", lines("フィリピン社"), "空欄", one("対応表の空欄")); print("KPI:", one("KPIの説明"))
    for r in kpis(): print("  ", *r)
    print("登録用のファイル:", upload())


def kpis():
    r2 = lambda v: v if v is None else round(v + 1e-9, 2)
    r = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('子会社'[子会社], '子会社'[並び順], 'KPIの調整'[数え方], \"a\", [報告の値], \"b\", [調整後の値], \"w\", [調整の理由], \"s\", [売上], \"c\", [1人あたり売上（調整前）], \"d\", [1人あたり売上（調整後）]), \"o\", '子会社'[子会社], \"n\", '子会社'[並び順], \"k\", 'KPIの調整'[数え方], \"a\", [a], \"b\", [b], \"w\", [w], \"s\", [s], \"c\", [c], \"d\", [d]), %s) ORDER BY [n]" % DEC)
    return [[x[0], float(x[3]), x[2], float(x[4]), x[5], x[6], r2(x[7]), r2(x[8])] for x in r if x[3] is not None]


def upload():
    """rows of the file for the consolidation system, or None when there is no file"""
    import csv, io
    p = "Files/ledger_upload/2026-12"; n = [os.path.basename(x["name"]) for x in d.listing(p)]
    if not n: return None
    assert n == ["adjust_2026-12.csv"], n
    return list(csv.reader(io.StringIO(d.lake("GET", p + "/" + n[0]).content.decode("utf-8-sig"))))


def kpi(done):
    r, w = kpis(), SCENE["kpi"]
    if done:
        ok("KPI: two companies changed, sales per head as in scene.json", [x[:4] + x[6:] for x in r] == [[x[0], x[2], x[3], x[4], x[6], x[7]] for x in w] and [x[4] or None for x in r] == [x[5] if x[2] != x[4] else None for x in w], r)
        two = [["SB01", "2026-12", "FTE", "148.0", "142.0", "-6.0", w[0][5]], ["SB03", "2026-12", "FTE", "250.0", "200.0", "-50.0", w[2][5]]]
        ok("file for the consolidation system: the two changed rows", upload() == [["org_id", "month", "item", "reported_value", "adjusted_value", "difference", "reason"]] + two, upload())
    else:
        ok("KPI: still the reported values, no reasons, no file for the consolidation system", [x[:4] for x in r] == [[x[0], x[2], x[3], x[2]] for x in w] and not any(x[4] for x in r) and upload() is None, (r, upload()))


def copy(changed=False):
    """The copies for showing a change of the PL form: the same model as the real one, without the new measure."""
    if "model_copy_id" not in d.ids(): print("--  コピーのモデルは、まだありません（copies で作ります）"); return
    m = lambda k: {x[0]: x[1] for x in q("EVALUATE SELECTCOLUMNS(INFO.VIEW.MEASURES(), \"n\", [Name], \"e\", [Expression])", k)}; a, b = m("model_id"), m("model_copy_id"); new = sorted(set(b) - set(a))
    ok("copy of the model: %s" % ("one new measure" if changed else "same measures as the real one"), {k: v for k, v in b.items() if k in a} == a and new == (["営業利益率"] if changed else []), new)


def merger():
    m = SCENE["merge"]; c = "'組織変更の一覧'[change_id] = \"CH01\""
    b = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('来年度の予算'[予算の部門], '来年度の予算'[org_id], \"v\", [来年度の予算（百万円）]), \"o\", '来年度の予算'[org_id], \"v\", [v]), %s) ORDER BY [o]" % c); e = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('今年度の見込み'[見込みの部門], '今年度の見込み'[org_id], \"v\", [今年度の見込み（百万円）]), \"o\", '今年度の見込み'[org_id], \"v\", [v]), %s) ORDER BY [o]" % c)
    r = q("EVALUATE CALCULATETABLE(SELECTCOLUMNS(SUMMARIZECOLUMNS('帳票と部門'[帳票], \"v\", [帳票の数]), \"o\", '帳票と部門'[帳票]), %s)" % c)
    ok("merger: budget, forecast, people, reports, view", [x[1] for x in b] == m["budget28"] and [x[1] for x in e] == m["forecast"] and one("入力する人と承認する人", c) == m["people_in_out"] and sorted(x[0] for x in r) == sorted(m["reports"]) and one("見える範囲を直す人", c) == m["view"], (b, e, r))
    t = q("EVALUATE SELECTCOLUMNS(FILTER('差の理由（完成版）', [子会社] = \"タイ社\" && [科目] = \"コンサルティング売上\"), \"a\", [見込み], \"b\", [連結会計], \"c\", [差], \"d\", [理由], \"e\", [記録した人], \"f\", FORMAT([記録した日], \"yyyy-mm-dd\"))"); w = SCENE["recon"][2]
    ok("reason of Thailand (reserve page)", t == [[w[2], w[3], w[4], w[5], w[7], w[8]]], t)


def type2():
    """Department map with history (Type 2): close the old rows, add new ones, total past months both ways. Everything is rolled back."""
    from deltalake import DeltaTable
    o = {"bearer_token": f.token("onelake"), "use_fabric_endpoint": "true"}; root = "abfss://%s@onelake.dfs.fabric.microsoft.com/%s/Tables/" % (d.WS, d.ids()["lakehouse_id"])
    cost = DeltaTable(root + "mart/dept_cost", storage_options=o).to_pandas(); chg = DeltaTable(root + "onto/org_change", storage_options=o).to_pandas()
    con = d.sql_open(False); cur = con.cursor()
    try:
        for x in chg.itertuples():
            n = cur.execute("SELECT COUNT(*) FROM dbo.org_map WHERE org_id = ? AND is_active = 1 AND valid_from >= ?", x.old_org_id, x.effective_date).fetchone()[0]
            if not n: cur.execute("UPDATE dbo.org_map SET is_active = 0, valid_to = DATEADD(day, -1, CAST(? AS date)) WHERE org_id = ? AND is_active = 1", x.effective_date, x.old_org_id)
            cur.execute("INSERT INTO dbo.org_map (source_id, org_id, org_name, report_org_id, report_org_name, ratio_pct, valid_from, valid_to, is_active) VALUES (?, ?, ?, ?, ?, ?, ?, '9999-12-31', 1)", "%s-%d" % (x.old_org_id, n + 1), x.old_org_id, x.old_org_name, x.new_org_id, x.new_org_name, x.ratio * 100, x.effective_date)
        rows = [tuple(r) for r in cur.execute("SELECT org_id, report_org_name, ratio_pct, CONVERT(char(7), valid_from, 120), CONVERT(char(7), valid_to, 120), is_active FROM dbo.org_map").fetchall()]
    finally: con.rollback(); con.close()
    def total(keep):
        s = {}
        for c in cost.itertuples():
            for r in rows:
                if r[0] == c.org_id and keep(r, c.month): s[r[1]] = s.get(r[1], 0) + c.amount_mil * float(r[2]) / 100
        return s
    old, new = total(lambda r, m: r[3] <= m <= r[4]), total(lambda r, m: r[5]); g = lambda s, *n: round(sum(s.get(x, 0) for x in n), 3)
    ok("Type 2: past months with the organisation of that time", "タレントマネジメント" not in old and g(old, "採用") > 0, old); ok("Type 2: past months with the new organisation", g(new, "タレントマネジメント") == g(old, "採用", "人材開発") and "採用" not in new and g(new, "社内IT", "AI推進") == g(old, "社内IT") and g(new, "ブランド・広報") == g(old, "マーケティング・広報"), new)
    ok("Type 2: both ways give the same total", round(sum(old.values()), 3) == round(sum(new.values()), 3)); print("   採用 %.1f + 人材開発 %.1f = タレントマネジメント %.1f" % (old["採用"], old["人材開発"], new["タレントマネジメント"]), "| rows left in the table:", d.sql_run("SELECT COUNT(*) FROM dbo.org_map")[0][0])


def permissions():
    """Rights of the role mgmt_editor, read from the catalogue. Trying them needs a real account: Fabric has neither CREATE USER ... WITHOUT LOGIN nor EXECUTE AS."""
    rows = d.sql_run(os.path.join(d.SUBS, "sql", "03_permissions.sql")); four = ("sub_allocation", "account_map", "diff_reason", "kpi_adjust")
    ok("role mgmt_editor: read and change four tables, read the list of accounts, nothing else", sorted(rows) == sorted([(t, r, "GRANT") for t in four for r in ("SELECT", "UPDATE")] + [("account_list", "SELECT", "GRANT")]), rows)
    n = d.sql_run("SELECT COUNT(*) FROM sys.database_permissions AS p JOIN sys.tables AS t ON t.object_id = p.major_id WHERE p.class = 1 AND p.grantee_principal_id = DATABASE_PRINCIPAL_ID('public')")[0][0]; ok("no table is open to everybody", n == 0, n)
    print("   people in the role:", d.sql_run("SELECT COUNT(*) FROM sys.database_role_members WHERE role_principal_id = DATABASE_PRINCIPAL_ID('mgmt_editor')")[0][0])


def together():
    """Five groups save at the same moment, each its own rows of the same tables (SQL, not the PowerTable screen). The old values are put back."""
    import threading, time
    tables = {"sub_allocation": ("allocation_id", "allocation_pct"), "account_map": ("map_id", "account_id"), "diff_reason": ("reason_id", "reason")}
    old = {t: d.sql_run("SELECT %s, org_id, %s FROM dbo.%s" % (k, v, t)) for t, (k, v) in tables.items()}; new = {"sub_allocation": 33.0, "account_map": "S03", "diff_reason": "同時に保存する試験"}
    orgs = sorted({r[1] for rows in old.values() for r in rows}); gate, out = threading.Barrier(len(orgs)), {}
    def save(org):
        con = d.sql_open(False); cur = con.cursor(); gate.wait(); t0 = time.time(); n = 0
        try:
            for t, (k, v) in tables.items():
                for r in old[t]:
                    if r[1] == org: cur.execute("UPDATE dbo.%s SET %s = ? WHERE %s = ?" % (t, v, k), new[t], r[0]); n += cur.rowcount
            cur.execute("WAITFOR DELAY '00:00:02'"); con.commit(); out[org] = (n, round(time.time() - t0, 1), None)
        except Exception as e: con.rollback(); out[org] = (n, round(time.time() - t0, 1), str(e)[:200])
        finally: con.close()
    t0 = time.time(); ts = [threading.Thread(target=save, args=(o,)) for o in orgs]; [x.start() for x in ts]; [x.join() for x in ts]
    done = all(r[2] == new[t] or (t == "sub_allocation" and float(r[2]) == new[t]) for t, (k, v) in tables.items() for r in d.sql_run("SELECT %s, org_id, %s FROM dbo.%s" % (k, v, t)))
    con = d.sql_open(False); cur = con.cursor()
    for t, (k, v) in tables.items(): [cur.execute("UPDATE dbo.%s SET %s = ? WHERE %s = ?" % (t, v, k), r[2], r[0]) for r in old[t]]
    con.commit(); con.close()
    ok("five groups saved at the same moment, no error, nobody waited (each keeps its rows 2 seconds)", len(orgs) == 5 and done and all(x[2] is None and x[1] < 4 for x in out.values()), out); print("  ", {o: "%d行 %.1f秒" % x[:2] for o, x in sorted(out.items())}, "| all together %.1f秒" % (time.time() - t0))


@settle
def start():
    ok("start: no December file, empty list", one("届いたファイル") == "0 / 4社" and not recon() and one("照合した行") == 0 and one("理由が未記入の行") == 0)
    ok("start: allocation before the change", segment("マレーシア社", "今の配賦率") in ([], [.52, .31, .17]) and [r[0] for r in d.sql_run("SELECT allocation_pct FROM dbo.sub_allocation WHERE org_id = 'SB01' ORDER BY sort_no")] == [52, 31, 17])
    ok("start: three blanks in the account map", one("対応表の空欄") == 3 and lines("フィリピン社").get("営業利益") is None); kpi(False); copy(); merger()


@settle
def end(before=False):
    r = recon(); ok("reconciliation: 72 lines compared, the 8 differences of scene.json", one("照合した行") == SCENE["recon_items"] and [[x[0], x[2], x[4], x[5], x[6]] for x in r] == [x[:5] for x in SCENE["recon"]], r)
    s = SCENE["seg"][0 if before else 1]; op = [round(x["sales"] - x["direct"] - x["common"], 1) for x in s]
    for m, k in (("売上", "sales"), ("直接費", "direct"), ("共通費", "common"), ("今の配賦率", "rate")): g = segment("マレーシア社", m); ok("Malaysia, " + k, [round(v, 4) for v in g] == [x[k] for x in s], g)
    g = segment("マレーシア社", "営業利益"); ok("Malaysia, operating profit %s = 32.5" % op, g == op and one("営業利益", "'子会社'[子会社] = \"マレーシア社\"", DEC) == 32.5, g)
    if not before:
        ok("every reason is written, same words as scene.json", [[x[7], x[8]] for x in r] == [[x[5], x[6]] for x in SCENE["recon"]] and one("理由が未記入の行") == 0, [x[7:] for x in r])
        ok("Philippines: PL on the common accounts", lines("フィリピン社") == {"売上": 66.9, "直接費": 39.0, "共通費": 17.5, "営業利益": 10.4}, lines("フィリピン社")); kpi(True)
    merger()


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # the Japanese text must not stop it when the output goes to a file or to another command
    for a in sys.argv[1:] or ["shown"]: globals()[a]()
    print(n_ok, "checks passed")
