# -*- coding: utf-8 -*-
"""Write the definition (TMDL) of the semantic model sm_sample_cost_plan from data/tables.

The data is part of the definition (import mode, no data source), so the model refreshes without credentials and
viewers need no permission on any source. Mail addresses never go into this repository: the table of users holds
placeholders here, and deploy.py fills in the real ones from a file outside the repository.

usage: python build_model.py            # writes fabric/planning/model
"""
import base64, json, os, shutil, uuid, zlib
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); T = os.path.join(ROOT, "data", "tables"); OUT = os.path.join(HERE, "model")
M = 1_000_000
csv = lambda n: pd.read_csv(os.path.join(T, n + ".csv"), dtype={"account_id": str})
tag = lambda *k: str(uuid.uuid5(uuid.UUID("6f0c1a52-2f0e-4f0d-9a53-000000000001"), "/".join(k)))
q = lambda n: "'" + n.replace("'", "''") + "'"
first = lambda m: m + "-01"  # month "2026-04" -> first day of the month, the grain of every plan table

# ---------- data ----------
date, org, acc, sacc = csv("dim_date"), csv("dim_org"), csv("dim_account"), csv("dim_sub_account")
date = pd.DataFrame({"日付": date.date, "年度": date.fiscal_year, "四半期": date.fiscal_quarter, "月": date.month_label, "月の順": date.fiscal_period, "年": date.month.str[:4], "年月": date.month.map(lambda m: "%s/%d" % (m[:4], int(m[5:]))), "年月の順": date.month.str.replace("-", "").astype(int), "SAPの年度": date.sap_fiscal_year})  # planning sheets use 年 > 月 (2026 > 4月). Under a fiscal year, the planning engine reads 1月 of FY27 as January 2026; and a formula cannot refer to a label such as 2026年 (letters after a number)
KIND = {"拠点": ("単体", 1, "拠点の利益", 1), "間接": ("単体", 1, "間接部門の費用", 2), "直接": ("単体", 1, "直接部門の費用", 3), "子会社": ("海外子会社", 2, "海外子会社の利益", 4)}
UNIT = {"MYR": 1000, "THB": 1000, "PHP": 1000, "IDR": M, "VND": M}
# the planning engine compares sort numbers as text, so every sort number of a table has the same number of digits
org = pd.DataFrame([[r.org_id, r.org_name, 101 + i, r.org_type, *KIND[r.org_type], r.unit_type, r.currency, UNIT.get(r.currency, 1)] for i, r in enumerate(org.itertuples())],
                   columns=["組織コード", "組織", "組織の順", "区分", "会社", "会社の順", "利益の区分", "利益の区分の順", "種類", "通貨", "通貨の単位"])
SITE = [("T01", "要員数", "headcount", 1, "平均", 10), ("T02", "中途採用", "experienced_hires", 1, "合計", 20), ("T03", "稼働率", "utilization", 1, "平均", 30), ("T04", "単価", "price_mil", 1, "平均", 40), ("T05", "1人あたり人件費", "labor_per_head_mil", 1, "平均", 50),
        ("T06", "売上（自社の要員）", "own_revenue", M, "合計", 60), ("T07", "売上（外注）", "partner_revenue", M, "合計", 70), ("T08", "人件費", "labor_cost", M, "合計", 80), ("T09", "外注費", "partner_cost", M, "合計", 90), ("T10", "プロジェクト経費", "project_expense", M, "合計", 100), ("T11", "利益", "site_profit", M, "合計", 130)]
SUBI = [("B01", "売上", "売上", 75), ("B02", "直接費", "直接費", 110), ("B03", "共通費", "共通費", 120), ("B04", "利益", "利益", 130)]
# one name has one sort number, because 科目グループ is sorted by グループの順
grp = {"人件費": 80}
for g in acc.account_group: grp.setdefault(g, 200 + 10 * len(grp))
account = [[r.account_id, r.account_name, 800 + int(r.sort_no) if r.account_group == "人件費" else 10 * grp[r.account_group] + 1, r.account_group, grp[r.account_group], "費用", "合計"] for r in acc.itertuples()]
account += [[c, "拠点の" + n if n == "人件費" else n, 10 * s, n, s, "拠点の項目", agg] for c, n, _, _, agg, s in SITE] + [[c, "子会社の" + n, 10 * s + 1, n, s, "子会社の項目", "合計"] for c, n, _, s in SUBI]
account = pd.DataFrame(account, columns=["科目コード", "科目", "科目の順", "科目グループ", "グループの順", "科目の種類", "年度の集計"]); account["科目の順"] += 10000; account["グループの順"] += 1000

lines = csv("fact_cost_lines"); lines = pd.DataFrame({"伝票番号": lines.document_no, "日付": lines.posting_date, "組織コード": lines.org_id, "科目コード": lines.account_id, "金額（円）": lines.amount_jpy, "取引先": lines.vendor, "摘要": lines.text})
b, f = csv("fact_cost_budget"), csv("fact_cost_forecast"); b.insert(0, "version", "予算")
cost = pd.concat([b, f])
cost = pd.DataFrame({"版": cost.version, "月初日": cost.month.map(first), "組織コード": cost.org_id, "科目コード": cost.account_id, "金額（円）": cost.amount_jpy})
sa, sp = csv("fact_site_actual"), csv("fact_site_plan"); sa["version"] = "実績"; sa["price_mil"] = (sa.own_revenue / M / (sa.headcount * sa.utilization)).round(4); sa["labor_per_head_mil"] = (sa.labor_cost / M / sa.headcount).round(4)
site = pd.concat([pd.DataFrame({"版": d.version, "月初日": d.month.map(first), "組織コード": d.org_id, "科目コード": c, "値": d[col] / unit}) for d in (sa, sp) for c, _, col, unit, _, _ in SITE])
pl = csv("sub_pl").merge(sacc[["account_id", "account_group"]], on="account_id").groupby(["org_id", "month", "account_group"]).amount_local.sum().unstack(); pl["利益"] = pl["売上"] - pl["直接費"] - pl["共通費"]; pl = pl.reset_index(); pl["version"] = "実績"
sv = csv("sub_plan").rename(columns={"sales_local": "売上", "direct_cost_local": "直接費", "common_cost_local": "共通費", "profit_local": "利益"})
sub = pd.concat([pd.DataFrame({"版": d.version, "月初日": d.month.map(first), "組織コード": d.org_id, "科目コード": c, "値": d[n]}) for d in (pl, sv) for c, _, n, _ in SUBI])
fx = csv("fx_rate"); fx = pd.DataFrame({"通貨": fx.currency, "月初日": fx.month.map(first), "種類": fx.rate_type, "種類の順": fx.rate_type.map({"期中平均": 1, "月末": 2, "予算": 3}), "レート": fx.rate_jpy})
nb = csv("next_year_site"); nb = pd.DataFrame({"版": nb.version, "月初日": "2027-04-01", "組織コード": nb.org_id, **{n: nb[c] for n, c in (("要員数", "headcount"), ("稼働率", "utilization"), ("単価", "price_mil"), ("1人あたり人件費", "labor_per_head_mil"), ("外注の利益", "partner_profit_mil"), ("利益", "site_profit_mil"), ("目標", "target_profit_mil"))}})
# five pairs of the workshop, the person of a client department of session 4, and two spare accounts (role 経営管理, so no department); the addresses are placeholders
PAIRS = [("HQ05", "ST01"), ("HQ06", "ST02"), ("HQ08", "ST03"), ("HQ10", "ST04"), ("HQ11", "ST05")]
users = pd.DataFrame([["tanto%d@example.com" % (i + 1), "担当者%d" % (i + 1), o] for i, p in enumerate(PAIRS) for o in p] + [["bu-tanto@example.com", "直接部門担当", "BU01"], ["yobi1@example.com", "予備1", None], ["yobi2@example.com", "予備2", None]], columns=["メールアドレス", "利用者", "組織コード"])

# ---------- TMDL ----------
TYPES = {"string": "type text", "int64": "Int64.Type", "double": "type number", "dateTime": "type date"}


def m_rows(df, types):
    """Power Query that holds the rows (the format of 'Enter data')."""
    s = lambda v: None if pd.isna(v) else str(int(v)) if isinstance(v, float) and v.is_integer() else repr(float(v)) if isinstance(v, float) else str(v)
    raw = json.dumps([[s(v) for v in r] for r in df.itertuples(index=False)], ensure_ascii=False, separators=(",", ":")).encode("utf-8"); z = zlib.compressobj(9, zlib.DEFLATED, -15); b64 = base64.b64encode(z.compress(raw) + z.flush()).decode()
    cols = ", ".join('#"%s" = _t' % c for c in df.columns); conv = ", ".join('{"%s", %s}' % (c, TYPES[types[c]]) for c in df.columns)
    return ["let", '    Source = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("%s", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [%s]),' % (b64, cols),
            '    Typed = Table.TransformColumnTypes(Source, {%s}, "en-US")' % conv, "in", "    Typed"]


def table(name, df, types, fmt=None, sort=None, hide=(), key=None, category=None, hidden=False, description=None, measures=""):
    o = (["/// " + description] if description else []) + ["table " + q(name)] + (["\tisHidden"] if hidden else []) + ["\tlineageTag: " + tag(name)] + (["\tdataCategory: " + category] if category else []) + [""]
    if measures: o.append(measures)
    for c in df.columns:
        o += ["\tcolumn " + q(c), "\t\tdataType: " + types[c]] + (["\t\tisHidden"] if c in hide else []) + (["\t\tisKey"] if c == key else [])
        f_ = (fmt or {}).get(c) or ("yyyy-mm-dd" if types[c] == "dateTime" else "0" if types[c] == "int64" else None)
        o += (["\t\tformatString: " + f_] if f_ else []) + ["\t\tlineageTag: " + tag(name, c), "\t\tsummarizeBy: none", "\t\tsourceColumn: " + c] + (["\t\tsortByColumn: " + q(sort[c])] if sort and c in sort else []) + [""]
    o += ["\tpartition %s = m" % q(name), "\t\tmode: import", "\t\tsource ="] + ["\t\t\t\t" + l for l in m_rows(df, types)] + [""]
    return "\n".join(o) + "\n"


def measure(name, dax, fmt="#,0.0", folder=None, desc=None, hidden=False):
    o = (["\t/// " + desc] if desc else []) + (["\tmeasure %s =" % q(name)] + ["\t\t\t" + l for l in dax.strip("\n").split("\n")])
    o += ["\t\tformatString: " + fmt] + (["\t\tisHidden"] if hidden else []) + (["\t\tdisplayFolder: " + folder] if folder else []) + ["\t\tlineageTag: " + tag("measure", name), ""]
    return "\n".join(o)


ty = lambda df, **k: {c: k.get(c, "string") for c in df.columns}
NOV = "DATE ( 2026, 11, 30 )"
C1, C2, C3, C4, C5 = "1 部門の費用（百万円）", "2 拠点の項目", "3 海外子会社（現地通貨）", "4 全社の利益（百万円）", "5 来年度の予算（百万円）"
ms = []
cost_v = lambda v: "DIVIDE ( CALCULATE ( SUM ( 'コスト計画'[金額（円）] ), 'コスト計画'[版] = \"%s\" ), 1000000 )" % v
act = lambda expr: "CALCULATE ( %s, KEEPFILTERS ( '日付'[日付] >= DATE ( 2026, 4, 1 ) && '日付'[日付] <= %s ) )" % (expr, NOV)
ms += [measure("費用の実績", "DIVIDE ( SUM ( 'コスト明細'[金額（円）] ), 1000000 )", folder=C1, desc="コスト明細の合計"),
       measure("費用の予算", cost_v("予算"), folder=C1),
       measure("費用の前回の見込み", "%s\n    + %s" % (act("[費用の実績]"), cost_v("前回")), folder=C1, desc="4〜11月は実績、12〜3月は前回の見込み"),
       measure("費用の今回の見込み", "%s\n    + %s" % (act("[費用の実績]"), cost_v("今回")), folder=C1, desc="入力した後の答え合わせに使う"),
       measure("費用の予算（実績のある月）", "VAR closedTo = CALCULATE ( MAX ( 'コスト明細'[日付] ), REMOVEFILTERS () )\nRETURN\n    CALCULATE ( [費用の予算], KEEPFILTERS ( '日付'[日付] <= closedTo ) )", folder=C1, desc="実績と同じ期間の予算。レポートの比較に使う"),
       measure("費用の実績（円）", "SUM ( 'コスト明細'[金額（円）] )", fmt="#,0", folder=C1),
       measure("入力の上限", "8 * [費用の予算]", folder=C1, desc="月の予算の8倍。千円単位の入力の間違いを止める"),
       measure("費用の差（実績−予算）", "IF ( NOT ISBLANK ( [費用の実績] ), [費用の実績] - [費用の予算（実績のある月）] )", fmt="+#,0.0;-#,0.0;0.0", folder=C1),
       measure("費用の差の割合", "DIVIDE ( [費用の差（実績−予算）], [費用の予算（実績のある月）] )", fmt="+0.0%;-0.0%;0.0%", folder=C1),
       measure("費用の前年の実績", "CALCULATE ( [費用の実績], DATEADD ( '日付'[日付], -1, YEAR ) )", folder=C1),
       measure("明細の件数", "COUNTROWS ( 'コスト明細' )", fmt="#,0", folder=C1)]
site_v = lambda v: """VAR r = CALCULATETABLE ( '拠点の数字', '拠点の数字'[版] = "%s" )
VAR total = SUMX ( r, '拠点の数字'[値] )
RETURN
    SWITCH (
        TRUE (),
        ISEMPTY ( r ), BLANK (),
        SELECTEDVALUE ( '科目'[科目] ) = "要員数", DIVIDE ( total, COUNTROWS ( SUMMARIZE ( r, '日付'[年月] ) ) ),
        SELECTEDVALUE ( '科目'[年度の集計] ) = "平均", AVERAGEX ( r, '拠点の数字'[値] ),
        total
    )""" % v
ms += [measure("拠点の" + n, site_v(v), fmt="#,0.0##", folder=C2) for n, v in (("実績", "実績"), ("予算", "予算"), ("前回の見込み", "前回"), ("今回の見込み", "今回"), ("案1", "案1"), ("案2", "案2"))]
# a measure of one kind of organization only: a sheet that is linked into another sheet passes its numbers on without its own filter
only = lambda m, k: "CALCULATE ( %s, KEEPFILTERS ( '組織'[区分] = \"%s\" ) )" % (m, k)
C6 = "8 計画シート用（部門の費用）"; LATER = [("実績", "[費用の実績]"), ("前回", "[費用の前回の見込み]"), ("今回", "[費用の今回の見込み]")]
ms += [measure("%s費用_%s" % (k, v), only(e, k), folder=C6) for k in ("間接", "直接") for v, e in LATER] + [measure("間接費用_最後", only("[費用の見込み（案2を反映）]", "間接"), folder=C6)]
CASE = ["1月の稼働率（％）", "3月の要員数（人）", "1〜3月の中途採用（人）", "売上", "人件費", "外注費、プロジェクト経費", "関西支社の利益", "今年度に減る採用費（採用部門）", "全社の営業利益"]
DEC = "'日付'[日付] >= DATE ( 2026, 4, 1 ) && '日付'[日付] <= DATE ( 2026, 12, 31 )"
ms += [measure("利益の実績（締めに使う）", """CALCULATE ( SUM ( '拠点の数字'[値] ), '拠点の数字'[版] = "実績", '科目'[科目コード] = "T11" )
    - [費用の実績]
    + CALCULATE ( [円換算の利益（実績）], KEEPFILTERS ( '日付'[日付] <= DATE ( 2026, 11, 30 ) ) )
    + CALCULATE ( [円換算の利益（今回）], KEEPFILTERS ( '日付'[日付] > DATE ( 2026, 11, 30 ) ) )""", folder="4 全社の利益（百万円）", desc="全社の着地見込みで、締めた月に使う。子会社の12月は、最終見込みを使う（連結会計の実績は、セッション4で照合する）"),
       measure("利益の今回の見込み", """CALCULATE ( SUM ( '拠点の数字'[値] ), '拠点の数字'[版] = "実績", '科目'[科目コード] = "T11", KEEPFILTERS ( %s ) )
    + CALCULATE ( SUM ( '拠点の数字'[値] ), '拠点の数字'[版] = "今回", '科目'[科目コード] = "T11" )
    - CALCULATE ( [費用の実績], KEEPFILTERS ( %s ) )
    - CALCULATE ( DIVIDE ( SUM ( 'コスト計画'[金額（円）] ), 1000000 ), 'コスト計画'[版] = "今回", KEEPFILTERS ( '日付'[日付] > DATE ( 2026, 12, 31 ) ) )
    + CALCULATE ( [円換算の利益（実績）], KEEPFILTERS ( '日付'[日付] >= DATE ( 2026, 4, 1 ) && '日付'[日付] <= %s ) )
    + [円換算の利益（今回）]""" % (DEC, DEC, "DATE ( 2026, 11, 30 )"), folder="4 全社の利益（百万円）", desc="12月の締めと、拠点の入力が終わった後の見込み。答え合わせに使う"),
       measure("案の値", """VAR v = SWITCH ( SELECTEDVALUE ( '案'[案] ), "基準案", "今回", "案1", "案1", "案2", "案2" )
VAR rowsDone = CALCULATETABLE ( '拠点の数字', '組織'[組織コード] = "ST02", '拠点の数字'[版] = "実績", %s )
VAR rowsBase = CALCULATETABLE ( '拠点の数字', '組織'[組織コード] = "ST02", '拠点の数字'[版] = "今回" )
VAR rowsCase = CALCULATETABLE ( '拠点の数字', '組織'[組織コード] = "ST02", '拠点の数字'[版] = v )
VAR fee = 3.1 * ( SUMX ( FILTER ( rowsBase, '拠点の数字'[科目コード] = "T02" ), '拠点の数字'[値] ) - SUMX ( FILTER ( rowsCase, '拠点の数字'[科目コード] = "T02" ), '拠点の数字'[値] ) )
RETURN
    IF (
        NOT ISEMPTY ( rowsCase ),
        SWITCH (
            SELECTEDVALUE ( '案'[項目] ),
            "1月の稼働率（％）", 100 * SUMX ( FILTER ( rowsCase, '拠点の数字'[科目コード] = "T03" && '拠点の数字'[月初日] = DATE ( 2027, 1, 1 ) ), '拠点の数字'[値] ),
            "3月の要員数（人）", SUMX ( FILTER ( rowsCase, '拠点の数字'[科目コード] = "T01" && '拠点の数字'[月初日] = DATE ( 2027, 3, 1 ) ), '拠点の数字'[値] ),
            "1〜3月の中途採用（人）", SUMX ( FILTER ( rowsCase, '拠点の数字'[科目コード] = "T02" ), '拠点の数字'[値] ) + 0,
            "売上", SUMX ( FILTER ( UNION ( rowsDone, rowsCase ), '拠点の数字'[科目コード] IN { "T06", "T07" } ), '拠点の数字'[値] ),
            "人件費", SUMX ( FILTER ( UNION ( rowsDone, rowsCase ), '拠点の数字'[科目コード] = "T08" ), '拠点の数字'[値] ),
            "外注費、プロジェクト経費", SUMX ( FILTER ( UNION ( rowsDone, rowsCase ), '拠点の数字'[科目コード] IN { "T09", "T10" } ), '拠点の数字'[値] ),
            "関西支社の利益", SUMX ( FILTER ( UNION ( rowsDone, rowsCase ), '拠点の数字'[科目コード] = "T11" ), '拠点の数字'[値] ),
            "今年度に減る採用費（採用部門）", fee,
            "全社の営業利益", IF ( COUNTROWS ( ALL ( '組織' ) ) = %d, CALCULATE ( [利益の今回の見込み], '日付'[年度] = "FY27" ) + SUMX ( FILTER ( rowsCase, '拠点の数字'[科目コード] = "T11" ), '拠点の数字'[値] ) - SUMX ( FILTER ( rowsBase, '拠点の数字'[科目コード] = "T11" ), '拠点の数字'[値] ) + fee )
        )
    )""" % (DEC, len(org)), fmt="#,0", folder="9 計画シート用（3つの案）", desc="関西支社の3つの案。金額はFY27の着地（百万円）。4〜12月は実績")]
# one measure per item and version, for the planning sheets that show the items as rows
SITE_ = "6 計画シート用（拠点の項目別）"; SUB_ = "7 計画シート用（子会社の項目別）"
sv_ = lambda c, v: "CALCULATE ( SUM ( '拠点の数字'[値] ), '拠点の数字'[版] = \"%s\", '科目'[科目コード] = \"%s\" )" % (v, c)
ITEMS = [("要員数", "T01"), ("中途採用", "T02"), ("稼働率（％）", "T03"), ("単価", "T04"), ("1人あたり人件費", "T05"), ("売上（自社の要員）", "T06"), ("売上（外注）", "T07"), ("人件費", "T08"), ("外注費", "T09"), ("プロジェクト経費", "T10"), ("利益", "T11")]
for n, c in ITEMS:
    k = "100 * " if c == "T03" else ""; f_ = "#,0" if c in ("T01", "T02", "T06", "T07", "T08", "T09", "T10", "T11") else "#,0.0" if c == "T03" else "#,0.000"
    a_ = {"T04": "DIVIDE ( %s, %s * %s )" % (sv_("T06", "実績"), sv_("T01", "実績"), sv_("T03", "実績")), "T05": "DIVIDE ( %s, %s )" % (sv_("T08", "実績"), sv_("T01", "実績"))}.get(c, k + sv_(c, "実績"))
    ms += [measure(n + "_実績", a_, fmt=f_, folder=SITE_)] + [measure("%s_%s" % (n, v), k + sv_(c, v), fmt=f_, folder=SITE_) for v in ("予算", "前回", "今回", "案1", "案2")]
    ms += [measure(n + "_最後", "VAR x = [%s_案2]\nRETURN\n    IF ( ISBLANK ( x ), [%s_今回], x )" % (n, n), fmt=f_, folder=SITE_, desc="拠点の入力と案2を反映した後の値。「セッション3の終わり」の状態に使う")]
ms += [measure("売上合計_" + v, "[売上（自社の要員）_%s] + [売上（外注）_%s]" % (v, v), fmt="#,0", folder=SITE_) for v in ("実績", "予算", "前回", "今回")]
ms += [measure("費用の見込み（案2を反映）", "[費用の今回の見込み]\n    - IF (\n        \"HQ05\" IN VALUES ( '組織'[組織コード] ) && \"採用費\" IN VALUES ( '科目'[科目グループ] ),\n        3.1 * CALCULATE ( [中途採用_今回] - [中途採用_案2], REMOVEFILTERS ( '組織' ), REMOVEFILTERS ( '科目' ), '組織'[組織コード] = \"ST02\" )\n    )", folder=C1, desc="関西支社の採用を4月以降に延ばしたときの費用。採用費は1名につき310万円")]
sb_ = lambda c, v: "CALCULATE ( SUM ( '子会社の数字'[値] ), '子会社の数字'[版] = \"%s\", '科目'[科目コード] = \"%s\" )" % (v, c)
ms += [measure("現地_%s_%s" % (n, v), sb_(c, v), fmt="#,0", folder=SUB_) for n, c in (("売上", "B01"), ("直接費", "B02"), ("共通費", "B03"), ("利益", "B04")) for v in ("実績", "前回", "今回")]
ms += [measure("換算レート（%s）" % k, "VAR cur = SELECTEDVALUE ( '組織'[通貨] )\nRETURN\n    CALCULATE ( AVERAGE ( '換算レート'[レート] ), '換算レート'[通貨] = cur, '換算レート'[種類] = \"%s\" )" % k, fmt="#,0.0000", folder=SUB_, desc="その子会社の通貨の、その月のレート") for k in ("期中平均", "月末", "予算")]
sub_v = lambda v: "CALCULATE ( SUM ( '子会社の数字'[値] ), '子会社の数字'[版] = \"%s\" )" % v
ms += [measure("子会社の実績", sub_v("実績"), fmt="#,0", folder=C3), measure("子会社の予算", sub_v("予算"), fmt="#,0", folder=C3),
       measure("子会社の前回の見込み", "%s\n    + %s" % (act("[子会社の実績]"), sub_v("前回")), fmt="#,0", folder=C3, desc="4〜11月は実績、12〜3月は前回の見込み"),
       measure("子会社の今回の見込み", "%s\n    + %s" % (act("[子会社の実績]"), sub_v("今回")), fmt="#,0", folder=C3, desc="12月の最終見込みと、1〜3月の見直しを入れた見込み"),
       measure("レート（円）", "IF ( HASONEVALUE ( '換算レート'[種類] ), AVERAGE ( '換算レート'[レート] ) )", fmt="#,0.0000", folder=C3, desc="1通貨あたりの円"), measure("金額の単位", "MAX ( '組織'[通貨の単位] )", fmt="#,0", folder=C3, desc="現地通貨の金額の単位。千の場合は1,000、百万の場合は1,000,000")]
yen = lambda v, rate: """SUMX (
    SUMMARIZE ( CALCULATETABLE ( '子会社の数字', '子会社の数字'[版] = "%s", '科目'[科目コード] = "B04" ), '組織'[組織コード], '組織'[通貨], '組織'[通貨の単位], '日付'[年月], '日付'[年度] ),
    VAR cur = '組織'[通貨]
    RETURN
        CALCULATE ( SUM ( '子会社の数字'[値] ), '子会社の数字'[版] = "%s", '科目'[科目コード] = "B04" ) * '組織'[通貨の単位] / 1000000
            * CALCULATE ( AVERAGE ( '換算レート'[レート] ), '換算レート'[通貨] = cur, '換算レート'[種類] = "%s" )
)""" % (v, v, rate)
ms += [measure("円換算の利益（実績）", yen("実績", "期中平均"), folder=C4), measure("円換算の利益（予算）", yen("予算", "予算"), folder=C4), measure("円換算の利益（前回）", yen("前回", "期中平均"), folder=C4), measure("円換算の利益（今回）", yen("今回", "期中平均"), folder=C4)]
sp_ = lambda v: "CALCULATE ( SUM ( '拠点の数字'[値] ), '拠点の数字'[版] = \"%s\", '科目'[科目コード] = \"T11\" )" % v
ms += [measure("利益の予算", "%s\n    - [費用の予算]\n    + [円換算の利益（予算）]" % sp_("予算"), folder=C4, desc="拠点と子会社は利益、間接部門と直接部門は費用をマイナスにして集める"),
       measure("利益の前回の見込み", "%s\n    + %s\n    - [費用の前回の見込み]\n    + %s\n    + [円換算の利益（前回）]" % (act(sp_("実績")), sp_("前回"), act("[円換算の利益（実績）]")), folder=C4, desc="4〜11月は実績、12〜3月は前回の見込み")]
nx = lambda col, v: "CALCULATE ( SUM ( '来年度の予算'[%s] ), '来年度の予算'[版] = \"%s\" )" % (col, v)
ms += [measure("来年度_今年度の着地", nx("利益", "今年度の着地"), fmt="#,0", folder=C5, desc="FY27の拠点の利益。12月の締めと、拠点の入力が終わった後の見込み"), measure("来年度_目標", nx("目標", "1st"), fmt="#,0", folder=C5)]
ms += [measure("来年度_" + v, nx("利益", v), folder=C5, desc=d) for v, d in (("1st", "1st Reviewの利益"), ("2nd", "入力カードのとおりに入れた後の利益。答え合わせに使う"), ("Final", "北海道支社を変えずに、合計を目標に合わせた後の利益。答え合わせに使う"))]
ms += [measure("来年度_%s_%s" % (n, v), k + nx(c, v), fmt=f_, folder=C5) for v in ("1st", "2nd") for n, c, k, f_ in (("要員数", "要員数", "", "#,0"), ("稼働率（％）", "稼働率", "100 * ", "#,0.0"))]
ms += [measure("来年度_" + n, nx(n, "1st"), fmt=f_, folder=C5, desc=d) for n, f_, d in (("単価", "#,0.000", "FY27の2%増"), ("1人あたり人件費", "#,0.000", "FY27の3%増"), ("外注の利益", "#,0", "外注の売上から、外注費を引いた額"))]

YEN = {"金額（円）": "int64"}; YF = {"金額（円）": "#,0"}
cases = pd.DataFrame([[c, 1 + i, n, 11 + j] for i, c in enumerate(("基準案", "案1", "案2")) for j, n in enumerate(CASE)], columns=["案", "案の順", "項目", "項目の順"])
TABLES = {
    "date": table("日付", date, ty(date, 日付="dateTime", 月の順="int64", 年月の順="int64", SAPの年度="int64"), sort={"月": "月の順", "年月": "年月の順"}, key="日付", category="Time", hide=("月の順", "年月の順"), description="FY25〜FY28。年度は4月に始まり、終わる年で呼ぶ（FY27は2026年4月〜2027年3月）"),
    "org": table("組織", org, ty(org, 組織の順="int64", 会社の順="int64", 利益の区分の順="int64", 通貨の単位="int64"), sort={"組織": "組織の順", "会社": "会社の順", "利益の区分": "利益の区分の順"}, hide=("組織の順", "会社の順", "利益の区分の順"), description="間接部門、直接部門、拠点、子会社を1つの表にまとめたもの"),
    "account": table("科目", account, ty(account, 科目の順="int64", グループの順="int64"), sort={"科目": "科目の順", "科目グループ": "グループの順"}, hide=("科目の順", "グループの順", "年度の集計"), description="国内の費用の科目、拠点の項目、子会社の項目"),
    "cost_lines": table("コスト明細", lines, ty(lines, 伝票番号="int64", 日付="dateTime", **YEN), fmt=YF, hide=("組織コード", "科目コード"), description="SAPのコスト明細。2025年4月〜2026年12月"),
    "cost_plan": table("コスト計画", cost, ty(cost, 月初日="dateTime", **YEN), fmt=YF, hidden=True, description="国内の部門別の予算、前回の見込み、今回の見込み"),
    "site": table("拠点の数字", site, ty(site, 月初日="dateTime", 値="double"), hidden=True, description="拠点の実績、予算、見込み、案。金額は百万円"),
    "subsidiary": table("子会社の数字", sub, ty(sub, 月初日="dateTime", 値="double"), hidden=True, description="子会社の実績、予算、見込み。現地通貨"),
    "fx": table("換算レート", fx, ty(fx, 月初日="dateTime", 種類の順="int64", レート="double"), fmt={"レート": "#,0.0000"}, sort={"種類": "種類の順"}, hide=("種類の順", "月初日"), description="1通貨あたりの円。通貨、月、種類ごとに1つ"),
    "next_budget": table("来年度の予算", nb, ty(nb, 月初日="dateTime", **{c: "double" for c in nb.columns[3:]}), hidden=True, description="拠点の年次予算（FY28）。今年度の着地と、1st、2nd、Final。金額は百万円、単価と人件費は1人1か月"),
    "cases": table("案", cases, ty(cases, 案の順="int64", 項目の順="int64"), sort={"案": "案の順", "項目": "項目の順"}, hide=("案の順", "項目の順"), description="3つの案の比較に使う、案と項目の組み合わせ"),
    "users": table("利用者", users, ty(users), hidden=True, description="ロール「担当者」で見える組織。メールアドレスは、配置するときに入れる"),
}
dummy = pd.DataFrame({"メモ": ["この表には、画面で使う数字（メジャー）だけを置く"]})
TABLES["numbers"] = table("数字", dummy, ty(dummy), hide=("メモ",), measures="\n".join(ms), description="画面で使う数字")
NAMES = dict(cases="案", date="日付", org="組織", account="科目", cost_lines="コスト明細", cost_plan="コスト計画", site="拠点の数字", subsidiary="子会社の数字", fx="換算レート", next_budget="来年度の予算", users="利用者", numbers="数字")
FACTS = (("コスト明細", "日付"), ("コスト計画", "月初日"), ("拠点の数字", "月初日"), ("子会社の数字", "月初日"), ("来年度の予算", "月初日"))
REL = [(t, c, d, k) for t, dc in FACTS for c, d, k in ((dc, "日付", "日付"), ("組織コード", "組織", "組織コード"), ("科目コード", "科目", "科目コード")) if not (t == "来年度の予算" and d == "科目")] + [("換算レート", "月初日", "日付", "日付")]


def write(p, s):
    p = os.path.join(OUT, *p.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(s)


def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    write("definition.pbism", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}}, indent=2) + "\n")
    write("definition/database.tmdl", "database\n\tcompatibilityLevel: 1606\n")
    write("definition/model.tmdl", "model Model\n\tculture: ja-JP\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: ja-JP\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n" + "\n".join("ref table " + q(NAMES[k]) for k in TABLES) + "\n\nref role '担当者'\nref role '経営管理'\n")
    write("definition/relationships.tmdl", "\n".join("relationship %s\n\tfromColumn: %s.%s\n\ttoColumn: %s.%s\n" % (tag("rel", t, c), q(t), q(c), q(d), q(k)) for t, c, d, k in REL))
    for k, s in TABLES.items(): write("definition/tables/%s.tmdl" % k, s)
    mine = "'組織'[組織コード] IN CALCULATETABLE ( VALUES ( '利用者'[組織コード] ), '利用者'[メールアドレス] = USERPRINCIPALNAME () )"
    write("definition/roles/tanto.tmdl", "/// 自分の部門と拠点だけが見える\nrole '担当者'\n\tmodelPermission: read\n\n\ttablePermission '組織' = %s\n\n\ttablePermission '利用者' = '利用者'[メールアドレス] = USERPRINCIPALNAME ()\n" % mine)
    write("definition/roles/mgmt.tmdl", "/// すべての部門と拠点が見える\nrole '経営管理'\n\tmodelPermission: read\n")
    n = {"コスト明細": len(lines), "コスト計画": len(cost), "拠点の数字": len(site), "子会社の数字": len(sub), "換算レート": len(fx), "来年度の予算": len(nb)}; size = sum(os.path.getsize(os.path.join(d, f_)) for d, _, fs in os.walk(OUT) for f_ in fs)
    print("rows:", n, "| tables:", len(TABLES), "| relationships:", len(REL), "| %.0f KB" % (size / 1024))


if __name__ == "__main__": main()
