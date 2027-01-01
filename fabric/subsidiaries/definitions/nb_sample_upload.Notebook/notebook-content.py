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

# # 連結会計システムに登録するファイルを作る（KPIの調整）
# 
# パイプライン `pl_sample_upload` が、このノートブックを動かします。
# 
# 1. 「変更の表」の「KPIの調整」で直した値を読む
# 2. 値を直した行だけを選ぶ
# 3. 登録用のファイルを1つ作る
# 
# 列の並びは、仮の形です。連結会計システムの取り込みの形に合わせるときは、下の `COLUMNS` を直します。
# 連結会計システムへのアップロードは、人が行います。このノートブックは、連結会計システムにはつなぎません。

# PARAMETERS CELL ********************

month = "2026-12"      # ファイルを作る月

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

import os, struct, time
import pandas as pd, pyodbc

SQL_SERVER, SQL_DATABASE = "{{sql_server}}", "{{sql_database}}"
FOLDER = f"/lakehouse/default/Files/ledger_upload/{month}"
FILE = f"{FOLDER}/adjust_{month}.csv"
COLUMNS = ["org_id", "month", "item", "reported_value", "adjusted_value", "difference", "reason"]   # 仮の形
started = time.time()


def read(statement, *values):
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
    cur.execute(statement, *values)
    data = pd.DataFrame.from_records([tuple(r) for r in cur.fetchall()], columns=[c[0] for c in cur.description])
    con.close()
    return data

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 1. 直した行だけを選ぶ

# CELL ********************

kpi = read("""
    SELECT org_id, org_name, month, kpi_name AS item, reported_value, adjusted_value, adjusted_value - reported_value AS difference, reason
    FROM dbo.kpi_adjust
    WHERE month = ? AND adjusted_value <> reported_value
    ORDER BY sort_no""", month)
empty = kpi[kpi.reason.isna() | (kpi.reason == "")]
for r in kpi.itertuples():
    print(f"{r.org_name} {r.item} {r.reported_value} → {r.adjusted_value}　{r.reason or '（理由が空）'}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# MARKDOWN ********************

# ## 2. ファイルを作る
# 
# 同じ月のファイルがあれば、新しい中身に置き換えます。直した行がなければ、見出しだけのファイルになります。

# CELL ********************

os.makedirs(FOLDER, exist_ok=True)
kpi[COLUMNS].to_csv(FILE, index=False, encoding="utf-8-sig", lineterminator="\r\n")   # Excelでも文字が正しく出る形
print("作ったファイル:", FILE.replace("/lakehouse/default/", ""), f"　{len(kpi)}行", f"（うち、理由が空の行 {len(empty)}）" if len(empty) else "")
notebookutils.notebook.exit(f"{len(kpi)} rows, {len(empty)} without a reason, {time.time() - started:.0f}s")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }
