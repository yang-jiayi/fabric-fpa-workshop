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

# # 毎月の取り込み（連結会計のPLと見込みの照合）
# 
# パイプライン `pl_sample_monthly` が、このノートブックを動かします。
# 
# 1. 決まった場所に置かれた、各社の連結会計のファイルを読む
# 2. 円に換算する（期中平均レート）
# 3. 見込みと比べる
# 4. 差が大きい行を、「差の理由」の表に並べる（理由を書くのは人）
# 5. 画面のデータを最新にする
# 
# 何回動かしても、同じファイルなら同じ結果になります。書いてもらった理由は消しません。

# PARAMETERS CELL ********************

month = "2026-12"      # 取り込む月
threshold = 1.0        # 理由を書いてもらう差の大きさ（百万円）

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

import datetime as dt, glob, os, struct, time
import pandas as pd, pyarrow as pa, pyodbc, requests
from deltalake import DeltaTable, write_deltalake

WORKSPACE, LAKEHOUSE = "{{workspace_id}}", "{{lakehouse_id}}"
SQL_SERVER, SQL_DATABASE = "{{sql_server}}", "{{sql_database}}"
MODEL = "{{model_id}}"
INBOX = f"/lakehouse/default/Files/ledger/{month}"
JST = dt.timezone(dt.timedelta(hours=9))
started = time.time()


def path(schema, name):
    return f"abfss://{WORKSPACE}@onelake.dfs.fabric.microsoft.com/{LAKEHOUSE}/Tables/{schema}/{name}"


def options():
    return {"bearer_token": notebookutils.credentials.getToken("storage"), "use_fabric_endpoint": "true"}


def read(schema, name):
    return DeltaTable(path(schema, name), storage_options=options()).to_pandas()


def save(df, schema, name, columns):
    fields = [pa.field(c, t) for c, t in columns.items()]
    data = pa.Table.from_pandas(df[list(columns)], schema=pa.schema(fields), preserve_index=False)
    write_deltalake(path(schema, name), data, mode="overwrite", schema_mode="overwrite", storage_options=options())


def sql(statement, rows=None):
    token = notebookutils.credentials.getToken("https://database.windows.net/").encode("utf-16-le")
    text = f"Driver={{ODBC Driver 18 for SQL Server}};Server={SQL_SERVER};Database={SQL_DATABASE};Encrypt=yes;Connection Timeout=60"
    for wait in (0, 10, 20, 30):   # データベースが休止していると、最初の接続に時間がかかる
        time.sleep(wait)
        try:
            con = pyodbc.connect(text, attrs_before={1256: struct.pack(f"<I{len(token)}s", len(token), token)}, autocommit=True)
            break
        except pyodbc.Error as error:
            last = error
    else:
        raise last
    cur = con.cursor()
    if rows is None:
        cur.execute(statement)
    else:
        cur.executemany(statement, rows)
    con.close()


STR, NUM, INT = pa.string(), pa.float64(), pa.int64()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 1. 置かれたファイルを読む

# CELL ********************

expected = {"org_id", "month", "account_id", "account_name", "segment_id", "currency", "unit", "amount_local"}
files = sorted(glob.glob(f"{INBOX}/*.csv"))
new, log = [], []
company = read("mart", "subsidiary").set_index("org_id")
for f in files:
    d = pd.read_csv(f, encoding="utf-8")
    name = os.path.basename(f)
    if set(d.columns) != expected:
        raise ValueError(f"{name}: 列が決まりと違います {sorted(set(d.columns) ^ expected)}")
    if d.org_id.nunique() != 1 or set(d.month) != {month} or d.duplicated(["account_id", "segment_id"]).any():
        raise ValueError(f"{name}: 1社、{month}だけで、同じ科目と区分が重ならないファイルを置いてください")
    org = d.org_id.iloc[0]
    if (d.currency != company.currency[org]).any() or (d.unit != company.unit[org]).any():
        raise ValueError(f"{name}: 通貨か単位が、{company.org_name[org]}の決まりと違います")
    new.append(d)
    log.append([name, org, company.org_name[org], len(d), dt.datetime.fromtimestamp(os.path.getmtime(f), JST).strftime("%Y-%m-%d %H:%M:%S")])
print("届いたファイル:", [x[0] for x in log])

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 2. 円に換算する
# 
# 連結会計の数字は、期中平均レートで換算します。金額の単位は百万円です。

# CELL ********************

past = read("dbo", "sub_pl")
past = past[past.month < month]
pl = pd.concat([past] + new, ignore_index=True)[["org_id", "month", "account_id", "segment_id", "amount_local"]]
rate = read("dbo", "fx_rate")
rate = rate[rate.rate_type == "期中平均"].set_index(["currency", "month"]).rate_jpy
pl["rate_jpy"] = [rate[company.currency[o], m] for o, m in zip(pl.org_id, pl.month)]
pl["amount_mil"] = [a * company.unit[o] * r / 1_000_000 for o, a, r in zip(pl.org_id, pl.amount_local, pl.rate_jpy)]
pl["segment_key"] = pl.org_id + "-" + pl.segment_id

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 3. 見込みと比べる
# 
# 画面と同じ桁（小数第1位）に丸めてから、差を出します。

# CELL ********************

account = read("mart", "account").sort_values("sort_no")
sign = account.set_index("account_id").sign
est = read("dbo", "sub_estimate")
est = est[est.month == month]
est["amount_mil"] = [a * company.unit[o] * r / 1_000_000 for o, a, r in zip(est.org_id, est.amount_local, est.rate_used)]
arrived = [x[1] for x in log]
lines = []
for org in arrived:
    e = est[est.org_id == org].set_index("account_id")
    r = pl[(pl.org_id == org) & (pl.month == month)].groupby("account_id").amount_mil.sum()
    if set(e.index) != set(r.index):
        raise ValueError(f"{company.org_name[org]}: 見込みと連結会計で、科目が合いません {sorted(set(e.index) ^ set(r.index))}")
    both = {a: (e.amount_mil[a], r[a]) for a in e.index}
    both["OP"] = tuple(sum(sign[a] * v[i] for a, v in both.items()) for i in (0, 1))
    for a in account.account_id:
        if a in both:
            x, y = (round(float(v), 1) for v in both[a])
            lines.append([f"{month}-{org}-{a}", org, month, a, x, y, round(x - y, 1), abs(round(x - y, 1))])
recon = pd.DataFrame(lines, columns=["recon_id", "org_id", "month", "account_id", "estimate_mil", "registered_mil", "diff_mil", "diff_size"])
recon["account_name"] = recon.account_id.map(account.set_index("account_id").account_name)
recon["org_name"] = recon.org_id.map(company.org_name)
recon["sort_no"] = recon.org_id.map(company.sort_no) * 100 + recon.account_id.map(account.set_index("account_id").sort_no)
big = recon[(recon.diff_size >= threshold) & (recon.account_id != "OP")]
print(f"照合した行 {len(recon)}、差が{threshold}以上の行 {(recon.diff_size >= threshold).sum()}（うち、理由を書く行 {len(big)}）")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

now = dt.datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S")
save(pl, "mart", "registered_pl", {"org_id": STR, "month": STR, "account_id": STR, "segment_id": STR, "segment_key": STR, "amount_local": INT, "rate_jpy": NUM, "amount_mil": NUM})
save(recon, "mart", "recon", {"recon_id": STR, "org_id": STR, "org_name": STR, "month": STR, "account_id": STR, "account_name": STR, "estimate_mil": NUM, "registered_mil": NUM, "diff_mil": NUM, "diff_size": NUM, "sort_no": INT})
save(pd.DataFrame([x + [now] for x in log], columns=["file_name", "org_id", "org_name", "row_count", "arrived_at", "loaded_at"]), "mart", "load_log",
     {"file_name": STR, "org_id": STR, "org_name": STR, "row_count": INT, "arrived_at": STR, "loaded_at": STR})

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 4. 差が大きい行を、「差の理由」の表に並べる
# 
# 金額だけを入れます。理由の列は、経営管理の担当者がPowerTableで書きます。すでに書いてある理由は、そのまま残します。

# CELL ********************

rows = [(r.recon_id, r.org_id, r.org_name, r.month, r.account_id, r.account_name, r.estimate_mil, r.registered_mil, r.diff_mil, int(r.sort_no)) for r in big.itertuples()]
if rows:
    sql("""
        MERGE dbo.diff_reason AS t
        USING (VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)) AS s (reason_id, org_id, org_name, month, account_id, account_name, estimate_mil, registered_mil, diff_mil, sort_no)
        ON t.reason_id = s.reason_id
        WHEN MATCHED THEN UPDATE SET estimate_mil = s.estimate_mil, registered_mil = s.registered_mil, diff_mil = s.diff_mil
        WHEN NOT MATCHED THEN INSERT (reason_id, org_id, org_name, month, account_id, account_name, estimate_mil, registered_mil, diff_mil, sort_no)
             VALUES (s.reason_id, s.org_id, s.org_name, s.month, s.account_id, s.account_name, s.estimate_mil, s.registered_mil, s.diff_mil, s.sort_no);""", rows)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 5. 画面のデータを最新にする

# CELL ********************

api = f"https://api.powerbi.com/v1.0/myorg/groups/{WORKSPACE}/datasets/{MODEL}/refreshes"
head = {"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}
answer = requests.post(api, headers=head, json={"type": "full", "commitMode": "transactional", "retryCount": 1}, timeout=60)
if answer.status_code == 202:
    detail = f"{api}/{answer.headers['x-ms-request-id']}"
    status = "Unknown"
    while status in ("Unknown", "InProgress", "NotStarted") and time.time() - started < 600:
        time.sleep(2)
        status = requests.get(detail, headers=head, timeout=60).json().get("status", "Unknown")
    print("モデルの更新:", status)
    if status not in ("Completed", "Unknown", "InProgress", "NotStarted"):
        raise RuntimeError("モデルの更新に失敗しました: " + requests.get(detail, headers=head, timeout=60).text[:1000])
else:
    print("モデルの更新は、ほかの更新と重なったため省きました:", answer.status_code, answer.text[:300])
print(f"かかった時間 {time.time() - started:.0f}秒")
notebookutils.notebook.exit(f"{len(files)} files, {len(recon)} rows, {int((recon.diff_size >= threshold).sum())} differences, {time.time() - started:.0f}s")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }
