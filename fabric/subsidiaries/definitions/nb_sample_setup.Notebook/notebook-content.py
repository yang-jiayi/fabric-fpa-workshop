# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "jupyter",
# META     "jupyter_kernel_name": "python3.12"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "{{lakehouse_id}}",
# META       "default_lakehouse_name": "lh_sample_workshop",
# META       "default_lakehouse_workspace_id": "{{workspace_id}}",
# META       "known_lakehouses": [
# META         {
# META           "id": "{{lakehouse_id}}"
# META         }
# META       ]
# META     }
# META   }
# META }

# MARKDOWN ********************

# # 準備と、始めの状態への戻し方（進行役用）
# 
# すぐ下のセルの `state` を、次の表のどれかに書きかえて、上の「Run all」を押します。前に使った人が書きかえたままのことがあるので、必ず見てください。いちばん下に「終わりました。状態: …」と出たら、できあがりです。1〜2分（`tables` は2〜3分）かかります。
# 
# | state | いつ使うか | 終わったときの状態 |
# |---|---|---|
# | `start` | セッション4の前 | 12月のファイルは届いていない。配賦率は変更前、対応表は3つ空欄、差の理由は空、KPIは報告の値のまま、登録用のファイルはない。部門の対応表は組織変更の前。「事業別PLのコピー」は、計算式と様式を変える前 |
# | `end` | セッション5の前。セッション4が途中で終わったとき | 4社のファイルが届き、入力カードのとおりに直した後。登録用のファイルもある |
# | `tables` | 最初の1回と、`data/tables` を作り直したとき | 30の表と、画面やOntologyで使う表を作り直してから、`start` にする |
# 
# 「変更の表」の画面は、前に読んだ値を覚えています。終わったら「変更の表」を開き、「差の理由」「配賦率」「対応表」「KPIの調整」のそれぞれで、いちばん下の「Refresh」を1回押します。

# PARAMETERS CELL ********************

state = "start"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

import datetime as dt, glob, json, os, shutil, struct, time
import pandas as pd, pyarrow as pa, pyodbc, requests
from deltalake import DeltaTable, write_deltalake

assert state in ("start", "end", "tables"), "state は start、end、tables のどれかにしてください"
WORKSPACE, LAKEHOUSE = "{{workspace_id}}", "{{lakehouse_id}}"
SQL_SERVER, SQL_DATABASE = "{{sql_server}}", "{{sql_database}}"
MONTH, FILES = "2026-12", "/lakehouse/default/Files"
STR, NUM, INT, DATE = pa.string(), pa.float64(), pa.int64(), pa.date32()


def path(schema, name):
    return f"abfss://{WORKSPACE}@onelake.dfs.fabric.microsoft.com/{LAKEHOUSE}/Tables/{schema}/{name}"


def options():
    return {"bearer_token": notebookutils.credentials.getToken("storage"), "use_fabric_endpoint": "true"}


def read(schema, name):
    return DeltaTable(path(schema, name), storage_options=options()).to_pandas()


def save(df, schema, name, columns=None):
    kind = lambda s: DATE if s.map(lambda v: isinstance(v, dt.date)).any() else INT if pd.api.types.is_integer_dtype(s) else NUM if pd.api.types.is_float_dtype(s) else STR
    columns = columns or {c: kind(df[c]) for c in df.columns}
    data = pa.Table.from_pandas(df[list(columns)], schema=pa.schema([pa.field(c, t) for c, t in columns.items()]), preserve_index=False)
    write_deltalake(path(schema, name), data, mode="overwrite", schema_mode="overwrite", storage_options=options())
    return len(df)


def csv(name, folder="tables"):
    """番号の列は文字、日付の列は日付として読む"""
    f = f"{FILES}/{folder}/{name}.csv"
    head = pd.read_csv(f, nrows=0).columns
    text = {c: str for c in head if c.endswith("_id") or c in ("local_account", "document_no", "month", "account_id_at_start", "account_id_answer")}
    d = pd.read_csv(f, dtype=text, keep_default_na=True)
    for c in head:
        if c in ("date", "valid_from", "valid_to", "posting_date", "effective_date", "recorded_at"):
            d[c] = d[c].map(dt.date.fromisoformat)
        elif d[c].dtype == object or c in text or str(d[c].dtype).startswith("str"):
            d[c] = d[c].astype(object).where(d[c].notna(), None)
    return d


def connect():
    token = notebookutils.credentials.getToken("https://database.windows.net/").encode("utf-16-le")
    text = f"Driver={{ODBC Driver 18 for SQL Server}};Server={SQL_SERVER};Database={SQL_DATABASE};Encrypt=yes;Connection Timeout=60"
    for wait in (0, 10, 20, 30):   # データベースが休止していると、最初の接続に時間がかかる
        time.sleep(wait)
        try:
            return pyodbc.connect(text, attrs_before={1256: struct.pack(f"<I{len(token)}s", len(token), token)}, autocommit=False)
        except pyodbc.Error as error:
            last = error
    raise last

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 1. 30の表を読み込む（`tables` のときだけ）

# CELL ********************

if state == "tables":
    count = {}
    for f in sorted(glob.glob(f"{FILES}/tables/*.csv")):
        n = os.path.basename(f)[:-4]
        count[n] = save(csv(n), "dbo", n)
    print(len(count), "表", count)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 2. 画面で使う表を作る（`tables` のときだけ）

# CELL ********************

r1 = lambda v: round(float(v), 1)
UNIT = {"MYR": 1000, "THB": 1000, "PHP": 1000, "IDR": 1_000_000, "VND": 1_000_000}
if state == "tables":
    org, acc, alloc = csv("dim_org"), csv("dim_sub_account"), csv("sub_allocation")
    sub = org[org.org_type == "子会社"][["org_id", "org_name", "currency"]].reset_index(drop=True)
    sub["unit"] = sub.currency.map(UNIT)
    sub["pl_type"] = sub.org_id.map(lambda o: "内訳なし" if o not in set(alloc.org_id) else "事業別PL" if alloc[alloc.org_id == o].segment_id.iloc[0].startswith("G") else "BU別PL")
    sub["sort_no"] = range(1, len(sub) + 1)
    save(sub, "mart", "subsidiary")

    order = {"売上": 1, "直接費": 2, "共通費": 3, "営業利益": 4}
    acc = pd.concat([acc, pd.DataFrame([["OP", "営業利益", "営業利益", 1, 90]], columns=acc.columns)], ignore_index=True)
    acc["group_sort"] = acc.account_group.map(order)
    save(acc, "mart", "account")

    seg = alloc[alloc.version == "変更前"].reset_index(drop=True)
    seg["segment_key"] = seg.org_id + "-" + seg.segment_id
    seg["base_pct"] = (seg.allocation_rate * 100).round(1)
    seg["sort_no"] = seg.segment_id.map({x: i for i, x in enumerate(seg.segment_id.drop_duplicates(), 1)})
    save(seg[["segment_key", "org_id", "segment_id", "segment_name", "base_pct", "sort_no"]], "mart", "segment")

    rate = csv("fx_rate")
    rate = rate[(rate.rate_type == "期中平均")].set_index(["currency", "month"]).rate_jpy
    ph = csv("new_company_pl_SB05_2026-12", "raw")
    ph["rate_jpy"] = rate["PHP", MONTH]
    ph["amount_mil"] = ph.amount_local * UNIT["PHP"] * ph.rate_jpy / 1_000_000
    ph["map_id"] = ph.org_id + "-" + ph.local_account
    ph["sort_no"] = range(1, len(ph) + 1)
    save(ph[["map_id", "org_id", "month", "local_account", "local_account_name", "amount_local", "rate_jpy", "amount_mil", "sort_no"]], "mart", "new_company_pl")

    cal = csv("dim_date").drop_duplicates("month")[["month", "month_label", "fiscal_year", "fiscal_quarter", "fiscal_period"]].reset_index(drop=True)
    cal["sort_no"] = range(1, len(cal) + 1)
    save(cal, "mart", "month")

    cost = csv("fact_cost_lines")
    cost["month"] = cost.posting_date.map(lambda d: d.strftime("%Y-%m"))
    cost = cost.groupby(["org_id", "month"], as_index=False).amount_jpy.sum()
    cost["amount_mil"] = cost.amount_jpy / 1_000_000
    save(cost[["org_id", "month", "amount_mil"]], "mart", "dept_cost")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 3. Ontologyで使う表を作る（`tables` のときだけ）
# 
# 当日の入力に左右されないように、完成した答えを入れます。金額は百万円、小数第1位までのDoubleです。

# CELL ********************

if state == "tables":
    people, op, rep, orep, chg, why = (csv(n) for n in ("dim_person", "org_person", "dim_report", "org_report", "org_change", "diff_reason"))
    budget, est, pl, dom = csv("next_year_budget"), csv("sub_estimate"), csv("sub_pl"), csv("dim_account")
    name = org.set_index("org_id").org_name.to_dict()
    title, person = people.set_index("person_id").title.to_dict(), people.set_index("person_id").person_name.to_dict()

    # 組織。2027年4月1日にできる新しい部門も入れる
    o = org[["org_id", "org_name", "org_type", "valid_from", "valid_to"]].copy()
    fresh = chg[~chg.new_org_id.isin(o.org_id)].drop_duplicates("new_org_id")
    kind = org.set_index("org_id").org_type
    o = pd.concat([o, pd.DataFrame({"org_id": fresh.new_org_id, "org_name": fresh.new_org_name, "org_type": fresh.old_org_id.map(kind), "valid_from": fresh.effective_date, "valid_to": dt.date(9999, 12, 31)})], ignore_index=True)
    save(o, "onto", "org")

    c = chg.copy()
    c["org_change_id"] = c.change_id + "-" + (c.groupby("change_id").cumcount() + 1).astype(str)
    save(c[["org_change_id", "change_id", "change_type", "old_org_id", "old_org_name", "new_org_id", "new_org_name", "ratio", "effective_date"]], "onto", "org_change")
    label = []
    for i, (k, d) in enumerate(c.groupby("change_id"), 1):
        olds, news, day = "、".join(d.old_org_name.drop_duplicates()), "、".join(d.new_org_name.drop_duplicates()), d.effective_date.iloc[0]
        label.append([k, f"{d.change_type.iloc[0]}：{olds} → {news}", d.change_type.iloc[0], f"{day.year}年{day.month}月{day.day}日", i])
    save(pd.DataFrame(label, columns=["change_id", "change_label", "change_type", "effective_label", "sort_no"]), "mart", "org_change")

    a = pd.concat([acc[["account_id", "account_name", "account_group"]].assign(used_by="海外子会社"), dom[["account_id", "account_name", "account_group"]].assign(used_by="国内"),
                   pd.DataFrame([["TOTAL", "費用の合計", "費用の合計", "国内"]], columns=["account_id", "account_name", "account_group", "used_by"])], ignore_index=True)
    save(a, "onto", "account")

    # 見込み（子会社の12月は科目別、間接部門は今年度の合計）と、連結会計の数字
    cur = sub.set_index("org_id").currency
    sign = acc.set_index("account_id").sign
    e = {(x.org_id, x.account_id): x.amount_local * UNIT[cur[x.org_id]] * x.rate_used / 1_000_000 for x in est.itertuples()}
    d = pl[pl.month == MONTH]
    r = {}
    for x in d.itertuples():
        r[x.org_id, x.account_id] = r.get((x.org_id, x.account_id), 0) + x.amount_local * UNIT[cur[x.org_id]] * rate[cur[x.org_id], MONTH] / 1_000_000
    for t in (e, r):
        for s in {k[0] for k in t}:
            t[s, "OP"] = sum(sign[k[1]] * v for k, v in t.items() if k[0] == s and k[1] != "OP")
    an = acc.set_index("account_id").account_name.to_dict()
    ks = [(s, k) for s in sub.org_id for k in acc.account_id if (s, k) in e]
    E = pd.DataFrame([[f"E-{MONTH}-{s}-{k}", s, name[s], MONTH, k, an[k], r1(e[s, k])] for s, k in ks], columns=["estimate_id", "org_id", "org_name", "period", "account_id", "account_name", "amount_mil_jpy"])
    P = pd.DataFrame([[f"E-FY27-{x.org_id}", x.org_id, x.org_name, "FY27", "TOTAL", "費用の合計", r1(x.current_forecast_jpy / 1_000_000)] for x in budget.itertuples()], columns=E.columns)
    save(pd.concat([E, P], ignore_index=True), "onto", "estimate")
    save(pd.DataFrame([[f"N-{MONTH}-{s}-{k}", s, name[s], MONTH, k, an[k], r1(r[s, k])] for s, k in ks], columns=["registered_id", "org_id", "org_name", "month", "account_id", "account_name", "amount_mil_jpy"]), "onto", "registered")
    save(pd.DataFrame([[f"B-{x.fiscal_year}-{x.org_id}", x.org_id, x.org_name, x.fiscal_year, r1(x.final_review_jpy / 1_000_000)] for x in budget.itertuples()], columns=["budget_id", "org_id", "org_name", "fiscal_year", "amount_mil_jpy"]), "onto", "next_budget")

    # 差の理由。差が1.0以上の8行に、理由と記録した人を付ける
    w = {(x.org_id, x.account_id): x for x in why.itertuples()}
    rows = []
    for s, k in ks:
        gap = round(r1(e[s, k]) - r1(r[s, k]), 1)
        if abs(gap) < 1:
            continue
        x = w.get((s, k)) or w.get((s, "ALL")) or next(v for q, v in w.items() if q[0] == s)
        text = x.reason if k != "OP" else f"{x.account_name}の差による。{x.reason}"
        rows.append([f"R-{MONTH}-{s}-{k}", s, name[s], MONTH, k, an[k], f"E-{MONTH}-{s}-{k}", f"N-{MONTH}-{s}-{k}", r1(e[s, k]), r1(r[s, k]), gap, text, x.reason_type, x.person_id, title[x.person_id], x.recorded_at])
    save(pd.DataFrame(rows, columns=["reason_id", "org_id", "org_name", "month", "account_id", "account_name", "estimate_id", "registered_id", "estimate_mil_jpy", "registered_mil_jpy", "diff_mil_jpy", "reason", "reason_type", "person_id", "recorded_by", "recorded_on"]), "onto", "diff_reason")

    save(people.assign(org_name=people.org_id.map(name))[["person_id", "person_name", "title", "org_id", "org_name"]], "onto", "person")
    save(rep, "onto", "report")
    save(orep.assign(org_report_id=orep.org_id + "-" + orep.report_id, org_name=orep.org_id.map(name), report_name=orep.report_id.map(rep.set_index("report_id").report_name))[["org_report_id", "org_id", "org_name", "report_id", "report_name"]], "onto", "org_report")
    # 担当の割り当て。入力と承認の人は自部門だけ、確認の人（経営管理）は担当する全部門が見える
    g = op.assign(assignment_id=op.org_id + "-" + op.person_id, org_name=op.org_id.map(name), person_name=op.person_id.map(person), person_title=op.person_id.map(title), view_scope=op.role.map(lambda x: "担当する全部門" if x == "確認" else "自部門だけ"))
    save(g[["assignment_id", "org_id", "org_name", "person_id", "person_name", "person_title", "role", "view_scope"]], "onto", "assignment")

    # 組織変更で直すもの。「どこを直すか」を1回の検索で答えられるように、5種類を1つの一覧にまとめる。種類ごとに名前を並べるだけで答えになるように、予算と見込みは、名前に組織と金額を入れる
    m = [[x.org_id, k, f"{x.org_name} {r1(v / 1_000_000):,.1f}百万円"] for x in budget.itertuples() for k, v in (("来年度の予算", x.final_review_jpy), ("今年度の見込み", x.current_forecast_jpy))]
    m += [[x.org_id, "担当者", x.person_name] for x in g[g.role != "確認"].itertuples()]
    m += [[x.org_id, "帳票", rep.set_index("report_id").report_name[x.report_id]] for x in orep.itertuples()]
    m += [[x.org_id, "見える範囲", x.person_name] for x in g[g.view_scope == "自部門だけ"].itertuples()]
    m = pd.DataFrame(m, columns=["org_id", "item_type", "item_name"])
    m["item_id"], m["org_name"] = m.org_id + "-" + (m.groupby("org_id").cumcount() + 1).map("{:02d}".format), m.org_id.map(name)
    save(m[["item_id", "org_id", "org_name", "item_type", "item_name"]], "onto", "org_item")

    # Ontologyは、レイクハウスのSQLの入口から読む。すぐ新しい中身が見えるように、入口を更新する
    answer = requests.post("https://api.fabric.microsoft.com/v1/workspaces/{{workspace_id}}/sqlEndpoints/{{endpoint_id}}/refreshMetadata", headers={"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}, json={}, timeout=120)
    print("SQLの入口の更新:", answer.status_code)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 4. PowerTableの5つの表を、始めの値か、直した後の値にする

# CELL ********************

done = state == "end"
alloc, amap, why, org, kpi = (read("dbo", n) for n in ("sub_allocation", "new_company_account_map", "diff_reason", "dim_org", "kpi_adjust"))
con = connect()
cur = con.cursor()
v = alloc[alloc.version == ("変更後" if done else "変更前")]
cur.executemany("UPDATE dbo.sub_allocation SET allocation_pct = ? WHERE allocation_id = ?", [(round(x.allocation_rate * 100, 1), f"{x.org_id}-{x.segment_id}") for x in v.itertuples()])
chosen = amap.account_id_answer if done else amap.account_id_at_start
cur.executemany("UPDATE dbo.account_map SET account_id = ? WHERE map_id = ?", [(None if pd.isna(a) else a, f"{o}-{k}") for a, o, k in zip(chosen, amap.org_id, amap.local_account)])
cur.execute("DELETE FROM dbo.diff_reason")
# KPIの調整。直すのは、報告の値と答えが違う行だけ
value = kpi.adjusted_value_answer if done else kpi.reported_value
cur.executemany("UPDATE dbo.kpi_adjust SET adjusted_value = ?, reason = ? WHERE kpi_id = ?", [(float(v), w if v != r else None, k) for v, r, w, k in zip(value, kpi.reported_value, kpi.reason_answer, kpi.kpi_id)])
# 部門の対応表（履歴つき）は、組織変更を入れる前の22行に戻す
dept = org[org.org_type.isin(["間接", "直接"])].sort_values("org_id", key=lambda s: s.map(lambda i: (i[:2] != "HQ", i)))
cur.execute("DELETE FROM dbo.org_map")
cur.executemany("INSERT INTO dbo.org_map (source_id, org_id, org_name, report_org_id, report_org_name, ratio_pct, valid_from, valid_to, is_active) VALUES (?, ?, ?, ?, ?, 100, '2024-04-01', '9999-12-31', 1)",
                [(f"{x.org_id}-1", x.org_id, x.org_name, x.org_id, x.org_name) for x in dept.itertuples()])
con.commit()
con.close()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 5. 「事業別PLのコピー」を、計算式と様式を変える前に戻す（`end` のときは、そのまま）
# 
# `Files/setup/copies.json` に、コピーのモデルとレポートの、始めの定義が入っています。送り直して、元の形にします。終わるのは、最後のセルで待ちます。

# CELL ********************

FABRIC = "https://api.fabric.microsoft.com/v1"
sent = []
if not done and os.path.exists(f"{FILES}/setup/copies.json"):
    for c in json.load(open(f"{FILES}/setup/copies.json", encoding="utf-8")):
        head = {"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}
        answer = requests.post(f"{FABRIC}/workspaces/{WORKSPACE}/items/{c['id']}/updateDefinition", headers=head, json={"definition": {"format": c["format"], "parts": c["parts"]}}, timeout=120)
        sent.append((c["name"], answer))


def finished(answer, limit=180):
    """送り直しが終わるまで待って、結果を返す"""
    if answer.status_code == 200:
        return "終わりました"
    since = time.time()
    while answer.status_code == 202 and time.time() - since < limit:
        time.sleep(2)
        head = {"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}
        state_now = requests.get(answer.headers["Location"], headers=head, timeout=60).json()
        if state_now.get("status") == "Succeeded":
            return "終わりました"
        if state_now.get("status") == "Failed":
            return "できませんでした: " + json.dumps(state_now, ensure_ascii=False)[:500]
    return f"できませんでした: {answer.status_code} {answer.text[:500]}"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 6. 連結会計のファイルを片付ける（または置く）。取り込みを1回動かす

# CELL ********************

inbox = f"{FILES}/ledger/{MONTH}"
os.makedirs(inbox, exist_ok=True)
for f in glob.glob(f"{inbox}/*"):
    os.remove(f)
if done:
    # 別の場所に写してから移す。「新しいファイル」の合図が出ないので、パイプラインは一緒に動かない
    os.makedirs(f"{FILES}/work", exist_ok=True)
    for f in sorted(glob.glob(f"{FILES}/raw/ledger_pl_*_{MONTH}.csv")):
        shutil.copyfile(f, f"{FILES}/work/{os.path.basename(f)}")
        os.rename(f"{FILES}/work/{os.path.basename(f)}", f"{inbox}/{os.path.basename(f)}")
    os.rmdir(f"{FILES}/work")
time.sleep(3)
print("取り込み:", notebookutils.notebook.run("nb_sample_load", 900, {"month": MONTH}))

# 連結会計に登録するファイル（KPIの調整）
shutil.rmtree(f"{FILES}/ledger_upload/{MONTH}", ignore_errors=True)
os.makedirs(f"{FILES}/ledger_upload/{MONTH}", exist_ok=True)
if done:
    print("登録用のファイル:", notebookutils.notebook.run("nb_sample_upload", 300, {"month": MONTH}))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

if done:
    con = connect()
    cur = con.cursor()
    ids = [x[0] for x in cur.execute("SELECT reason_id FROM dbo.diff_reason").fetchall()]
    w = {(x.org_id, x.account_id): x for x in why.itertuples()}
    for i in ids:
        s, k = i[8:12], i[13:]
        x = w.get((s, k)) or w[s, "ALL"]
        cur.execute("UPDATE dbo.diff_reason SET reason = ?, reason_type = ? WHERE reason_id = ?", x.reason, x.reason_type, i)
    con.commit()
    con.close()
for name, answer in sent:
    print(name, "を元に戻す:", finished(answer))
print("終わりました。状態:", "セッション4の終わり（セッション5の始め）" if done else "セッション4の始め")
print("次に「変更の表」を開き、4つのシートで、いちばん下の「Refresh」を1回ずつ押してください。")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }
