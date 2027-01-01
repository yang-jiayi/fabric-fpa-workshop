# -*- coding: utf-8 -*-
"""Write the TMDL files of the semantic model sm_sample_subsidiary ("子会社").

usage: python fabric/subsidiaries/build/model_def.py
The tables read Delta files directly (Direct Lake on OneLake): the lakehouse, and the SQL database that OneLake mirrors automatically.
Ids stay as {{tokens}} in the files; deploy.py fills them in.
"""
import os, shutil

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "definitions", "sm_sample_subsidiary.SemanticModel")
H, S = dict(hidden=True), lambda c: dict(sort=c)
MIL, PCT = "#,0.0;-#,0.0;0.0", "0.0%;-0.0%;0.0%"

# name: (source, schema, table, [(column, type, source column, options)])
TABLES = {
    "子会社": ("lakehouse", "mart", "subsidiary", [("org_id", "string", "org_id", H), ("子会社", "string", "org_name", S("並び順")), ("通貨", "string", "currency", {}), ("PLの種類", "string", "pl_type", {}), ("並び順", "int64", "sort_no", H)]),
    "科目": ("lakehouse", "mart", "account", [("account_id", "string", "account_id", H), ("科目", "string", "account_name", S("並び順")), ("区分", "string", "account_group", S("区分の順")), ("並び順", "int64", "sort_no", H), ("区分の順", "int64", "group_sort", H)]),
    "事業・BU": ("lakehouse", "mart", "segment", [("segment_key", "string", "segment_key", H), ("org_id", "string", "org_id", H), ("事業・BU", "string", "segment_name", S("並び順")), ("base_pct", "double", "base_pct", H), ("並び順", "int64", "sort_no", H)]),
    "月": ("lakehouse", "mart", "month", [("年月", "string", "month", S("並び順")), ("月", "string", "month_label", S("年度の中の順")), ("年度", "string", "fiscal_year", {}), ("四半期", "string", "fiscal_quarter", {}), ("年度の中の順", "int64", "fiscal_period", H), ("並び順", "int64", "sort_no", H)]),
    "連結会計のPL": ("lakehouse", "mart", "registered_pl", [("org_id", "string", "org_id", H), ("month", "string", "month", H), ("account_id", "string", "account_id", H), ("segment_key", "string", "segment_key", H), ("amount_mil", "double", "amount_mil", H)]),
    "フィリピン社のPL": ("lakehouse", "mart", "new_company_pl", [("map_id", "string", "map_id", H), ("org_id", "string", "org_id", H), ("month", "string", "month", H), ("amount_mil", "double", "amount_mil", H)]),
    "照合": ("lakehouse", "mart", "recon", [("recon_id", "string", "recon_id", H), ("org_id", "string", "org_id", H), ("account_id", "string", "account_id", H), ("estimate_mil", "double", "estimate_mil", H), ("registered_mil", "double", "registered_mil", H), ("diff_mil", "double", "diff_mil", H), ("差の大きさ", "double", "diff_size", H)]),
    "取り込みの記録": ("lakehouse", "mart", "load_log", [("ファイル名", "string", "file_name", {}), ("届いた会社", "string", "org_name", {}), ("行数", "int64", "row_count", {}), ("届いた時刻", "string", "arrived_at", {}), ("取り込んだ時刻", "string", "loaded_at", {})]),
    "配賦率": ("sqldb", "dbo", "sub_allocation", [("allocation_id", "string", "allocation_id", H), ("org_id", "string", "org_id", H), ("allocation_pct", "decimal", "allocation_pct", H)]),
    "対応表": ("sqldb", "dbo", "account_map", [("map_id", "string", "map_id", H), ("現地の科目コード", "string", "local_account", {}), ("現地の科目名", "string", "local_account_name", {}), ("account_id", "string", "account_id", H)]),
    "差の理由": ("sqldb", "dbo", "diff_reason", [("reason_id", "string", "reason_id", H), ("理由（元）", "string", "reason", H), ("理由の種類（元）", "string", "reason_type", H)]),
    "差の理由（完成版）": ("lakehouse", "onto", "diff_reason", [("reason_id", "string", "reason_id", H), ("子会社", "string", "org_name", {}), ("科目", "string", "account_name", {}), ("月", "string", "month", {}), ("見込み", "double", "estimate_mil_jpy", dict(fmt=MIL)), ("連結会計", "double", "registered_mil_jpy", dict(fmt=MIL)), ("差", "double", "diff_mil_jpy", dict(fmt=MIL)), ("理由", "string", "reason", {}), ("理由の種類", "string", "reason_type", {}), ("記録した人", "string", "recorded_by", {}), ("記録した日", "dateTime", "recorded_on", dict(fmt="yyyy/m/d"))]),
    "組織変更の一覧": ("lakehouse", "mart", "org_change", [("change_id", "string", "change_id", H), ("組織変更", "string", "change_label", S("並び順")), ("種類", "string", "change_type", {}), ("いつから", "string", "effective_label", {}), ("並び順", "int64", "sort_no", H)]),
    "組織変更": ("lakehouse", "onto", "org_change", [("org_change_id", "string", "org_change_id", H), ("change_id", "string", "change_id", H), ("old_org_id", "string", "old_org_id", H), ("元の部門", "string", "old_org_name", {}), ("new_org_id", "string", "new_org_id", H), ("新しい部門", "string", "new_org_name", {}), ("割合", "double", "ratio", dict(fmt="0%"))]),
    "来年度の予算": ("lakehouse", "onto", "next_budget", [("org_id", "string", "org_id", H), ("予算の部門", "string", "org_name", {}), ("年度", "string", "fiscal_year", {}), ("budget_mil", "double", "amount_mil_jpy", H)]),
    "今年度の見込み": ("lakehouse", "onto", "estimate", [("org_id", "string", "org_id", H), ("見込みの部門", "string", "org_name", {}), ("期間", "string", "period", {}), ("forecast_mil", "double", "amount_mil_jpy", H)]),
    "担当の割り当て": ("lakehouse", "onto", "assignment", [("org_id", "string", "org_id", H), ("担当する部門", "string", "org_name", {}), ("person_id", "string", "person_id", H), ("名前", "string", "person_name", {}), ("立場", "string", "person_title", {}), ("役割", "string", "role", {}), ("見える範囲", "string", "view_scope", {})]),
    "帳票と部門": ("lakehouse", "onto", "org_report", [("org_id", "string", "org_id", H), ("載る部門", "string", "org_name", {}), ("report_id", "string", "report_id", H), ("帳票", "string", "report_name", {})]),
    "部門別の費用": ("lakehouse", "mart", "dept_cost", [("org_id", "string", "org_id", H), ("month", "string", "month", H), ("amount_mil", "double", "amount_mil", H)]),
    "KPIの調整": ("sqldb", "dbo", "kpi_adjust", [("kpi_id", "string", "kpi_id", H), ("org_id", "string", "org_id", H), ("month", "string", "month", H), ("KPI", "string", "kpi_name", {}), ("数え方", "string", "definition", {}), ("調整の理由（元）", "string", "reason", H), ("reported_value", "decimal", "reported_value", H), ("adjusted_value", "decimal", "adjusted_value", H)]),
}

RELATIONSHIPS = [("連結会計のPL", "org_id", "子会社", "org_id"), ("連結会計のPL", "account_id", "科目", "account_id"), ("連結会計のPL", "segment_key", "事業・BU", "segment_key"), ("連結会計のPL", "month", "月", "年月"),
                 ("フィリピン社のPL", "org_id", "子会社", "org_id"), ("フィリピン社のPL", "map_id", "対応表", "map_id"), ("フィリピン社のPL", "month", "月", "年月"), ("対応表", "account_id", "科目", "account_id"),
                 ("配賦率", "org_id", "子会社", "org_id"), ("配賦率", "allocation_id", "事業・BU", "segment_key"),
                 ("照合", "org_id", "子会社", "org_id"), ("照合", "account_id", "科目", "account_id"), ("差の理由", "reason_id", "照合", "recon_id"),
                 ("組織変更", "change_id", "組織変更の一覧", "change_id"), ("KPIの調整", "org_id", "子会社", "org_id"), ("KPIの調整", "month", "月", "年月"), ("部門別の費用", "month", "月", "年月")]

OLD = "TREATAS(VALUES('組織変更'[old_org_id]), %s)"
group = lambda m, g: "CALCULATE([%s], REMOVEFILTERS('科目'), '科目'[区分] = \"%s\")" % (m, g)
# table: [(measure, expression, format, options)]
MEASURES = {
    "連結会計のPL": [
        ("金額の元", "SUM('連結会計のPL'[amount_mil]) + SUM('フィリピン社のPL'[amount_mil])", MIL, H),
        ("共通費の配賦", """VAR byrate =
    SUMX(
        '配賦率',
        VAR o = '配賦率'[org_id]
        VAR common = CALCULATE([金額の元], REMOVEFILTERS('事業・BU'), KEEPFILTERS('科目'[区分] = "共通費"), KEEPFILTERS(TREATAS({ o }, '子会社'[org_id])))
        RETURN common * '配賦率'[allocation_pct] / 100
    )
RETURN IF(ISFILTERED('事業・BU'), byrate, CALCULATE([金額の元], KEEPFILTERS('科目'[区分] = "共通費")))""", MIL, H),
        ("共通費の配賦（変更前）", """VAR byrate =
    SUMX(
        '事業・BU',
        VAR o = '事業・BU'[org_id]
        VAR p = '事業・BU'[base_pct]
        VAR common = CALCULATE([金額の元], REMOVEFILTERS('事業・BU'), KEEPFILTERS('科目'[区分] = "共通費"), KEEPFILTERS(TREATAS({ o }, '子会社'[org_id])))
        RETURN common * p / 100
    )
RETURN IF(ISFILTERED('事業・BU'), byrate, CALCULATE([金額の元], KEEPFILTERS('科目'[区分] = "共通費")))""", MIL, H),
        ("対応表の空欄", "CALCULATE(COUNTROWS(FILTER('対応表', ISBLANK('対応表'[account_id]) || '対応表'[account_id] = \"\")), REMOVEFILTERS('科目')) + 0", "0", {}),
        ("売上", "ROUND(%s, 1)" % group("金額の元", "売上"), MIL, {}),
        ("直接費", "ROUND(%s, 1)" % group("金額の元", "直接費"), MIL, {}),
        ("共通費", "ROUND(%s, 1)" % group("共通費の配賦", "共通費"), MIL, {}),
        ("営業利益", """// 事業ごとの利益は、画面に出ている金額（小数第1位）どうしの引き算。会社の合計は、丸める前の金額から計算して照合の一覧と合わせる
VAR shown = ROUND([売上] - [直接費] - [共通費], 1)
VAR raw = ROUND(%s - %s - %s, 1)
VAR notyet = SELECTEDVALUE('子会社'[org_id]) = "SB05" && [対応表の空欄] > 0
RETURN IF(notyet, BLANK(), IF(ISFILTERED('事業・BU'), shown, raw))""" % (group("金額の元", "売上"), group("金額の元", "直接費"), group("共通費の配賦", "共通費")), MIL, {}),
        ("営業利益（変更前）", """VAR common = %s
VAR shown = ROUND([売上] - [直接費] - ROUND(common, 1), 1)
RETURN IF(ISFILTERED('事業・BU'), shown, [営業利益])""" % group("共通費の配賦（変更前）", "共通費"), MIL, {}),
        ("営業利益の変化", "ROUND([営業利益] - [営業利益（変更前）], 1)", "+#,0.0;-#,0.0;0.0", {}),
        ("PLの金額", """VAR g = SELECTEDVALUE('科目'[区分])
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(g), BLANK(),
        g = "営業利益", [営業利益],
        g = "共通費", ROUND([共通費の配賦], 1),
        ROUND([金額の元], 1)
    )""", MIL, {}),
        ("今の配賦率", "DIVIDE(SUM('配賦率'[allocation_pct]), 100)", "0.0%", {}),
        ("変更前の配賦率", "DIVIDE(CALCULATE(SUM('事業・BU'[base_pct]), TREATAS(VALUES('子会社'[org_id]), '事業・BU'[org_id])), 100)", "0.0%", {}),
        ("配賦率の確認", """VAR t = ROUND(CALCULATE(SUM('配賦率'[allocation_pct]), REMOVEFILTERS('事業・BU')), 1)
RETURN IF(HASONEVALUE('子会社'[子会社]), IF(t = 100, "配賦率の合計は100%です。", "配賦率の合計が" & FORMAT(t, "0.0") & "%です。100%になるように直してください。"))""", None, {}),
        ("登録していない科目", "IF([対応表の空欄] = 0, \"対応表は、すべて登録されています。\", \"対応表に、空欄が\" & [対応表の空欄] & \"つあります。登録すると、フィリピン社の営業利益が出ます。\")", None, {}),
        ("現地の金額", "CALCULATE(SUM('フィリピン社のPL'[amount_mil]))", MIL, {}),
        ("対応する共通の科目", "VAR a = SELECTEDVALUE('対応表'[account_id])\nVAR n = LOOKUPVALUE('科目'[科目], '科目'[account_id], a)\nRETURN IF(NOT ISBLANK(SELECTEDVALUE('対応表'[map_id])), IF(ISBLANK(a) || a = \"\", \"（未登録）\", n))", None, {}),
    ],
    "照合": [
        ("見込み", "SUM('照合'[estimate_mil])", MIL, {}),
        ("連結会計", "SUM('照合'[registered_mil])", MIL, {}),
        ("差", "SUM('照合'[diff_mil])", "+#,0.0;-#,0.0;0.0", {}),
        ("届いたファイル", "COUNTROWS('取り込みの記録') + 0 & \" / 4社\"", None, {}),
        ("照合した行", "COUNTROWS('照合') + 0", "0", {}),
        ("差が1.0以上の行", "COUNTROWS(FILTER('照合', '照合'[差の大きさ] >= 1)) + 0", "0", {}),
        ("理由が未記入の行", "COUNTROWS(FILTER('差の理由', ISBLANK('差の理由'[理由（元）]) || '差の理由'[理由（元）] = \"\")) + 0", "0", {}),
        ("理由", """// 営業利益の差は、同じ会社の科目の差から生まれるので、その理由を出す
VAR own = SELECTEDVALUE('差の理由'[理由（元）])
VAR same = CALCULATE(CONCATENATEX(DISTINCT('差の理由'[理由（元）]), '差の理由'[理由（元）], "、"), REMOVEFILTERS('科目'))
VAR op = SELECTEDVALUE('照合'[account_id]) = "OP"
VAR t = IF(op, same, own)
RETURN IF(NOT ISBLANK([差]), IF(ISBLANK(t) || t = "", IF(op, "（科目の差による）", "（未記入）"), t))""", None, {}),
        ("理由の種類", """VAR own = SELECTEDVALUE('差の理由'[理由の種類（元）])
VAR same = CALCULATE(CONCATENATEX(DISTINCT('差の理由'[理由の種類（元）]), '差の理由'[理由の種類（元）], "、"), REMOVEFILTERS('科目'))
VAR t = IF(SELECTEDVALUE('照合'[account_id]) = "OP", same, own)
RETURN IF(NOT ISBLANK([差]), t)""", None, {}),
        ("照合の説明", """VAR n = COUNTROWS('取り込みの記録') + 0
RETURN
    SWITCH(
        TRUE(),
        n = 0, "12月のファイルを待っています。4社のファイルを決まった場所に置くと、ここに差の一覧が出ます。",
        n < 4, n & "社のファイルが届きました。残りは" & 4 - n & "社です。",
        "4社の" & [照合した行] & "行を比べました。差が100万円以上の" & [差が1.0以上の行] & "行だけを表示しています。"
    )""", None, {}),
    ],
    "組織変更": [
        ("来年度の予算（百万円）", "CALCULATE(SUM('来年度の予算'[budget_mil]), %s)" % (OLD % "'来年度の予算'[org_id]"), "#,0", {}),
        ("今年度の見込み（百万円）", "CALCULATE(SUM('今年度の見込み'[forecast_mil]), '今年度の見込み'[期間] = \"FY27\", %s)" % (OLD % "'今年度の見込み'[org_id]"), MIL, {}),
        ("入力する人と承認する人", "CALCULATE(DISTINCTCOUNT('担当の割り当て'[person_id]), KEEPFILTERS('担当の割り当て'[役割] IN { \"入力\", \"承認\" }), %s)" % (OLD % "'担当の割り当て'[org_id]"), "0", {}),
        ("帳票の数", "CALCULATE(DISTINCTCOUNT('帳票と部門'[report_id]), %s)" % (OLD % "'帳票と部門'[org_id]"), "0", {}),
        ("見える範囲を直す人", "CALCULATE(DISTINCTCOUNT('担当の割り当て'[person_id]), KEEPFILTERS('担当の割り当て'[見える範囲] = \"自部門だけ\"), %s)" % (OLD % "'担当の割り当て'[org_id]"), "0", {}),
        ("費用（変更前の組織）", "CALCULATE(SUM('部門別の費用'[amount_mil]), %s)" % (OLD % "'部門別の費用'[org_id]"), MIL, {}),
        ("費用（変更後の組織）", "SUMX('組織変更', '組織変更'[割合] * CALCULATE(SUM('部門別の費用'[amount_mil]), TREATAS({ '組織変更'[old_org_id] }, '部門別の費用'[org_id])))", MIL, {}),
        ("いつから変わるか", "SELECTEDVALUE('組織変更の一覧'[いつから])", None, {}),
    ],
    "KPIの調整": [
        ("報告の値", "SUM('KPIの調整'[reported_value])", "#,0.0", {}),
        ("調整後の値", "SUM('KPIの調整'[adjusted_value])", "#,0.0", {}),
        ("調整の理由", "SELECTEDVALUE('KPIの調整'[調整の理由（元）])", None, {}),
        ("KPIの会社の売上", "IF(NOT ISEMPTY('KPIの調整'), [売上])", MIL, {}),
        ("1人あたり売上（調整前）", "DIVIDE([売上], [報告の値])", "0.00", {}),
        ("1人あたり売上（調整後）", "DIVIDE([売上], [調整後の値])", "0.00", {}),
        ("KPIの説明", """VAR n = COUNTROWS(FILTER('KPIの調整', 'KPIの調整'[adjusted_value] <> 'KPIの調整'[reported_value])) + 0
VAR noreason = COUNTROWS(FILTER('KPIの調整', 'KPIの調整'[adjusted_value] <> 'KPIの調整'[reported_value] && (ISBLANK('KPIの調整'[調整の理由（元）]) || 'KPIの調整'[調整の理由（元）] = ""))) + 0
RETURN
    SWITCH(
        TRUE(),
        n = 0, "まだ調整していません。各社が報告した値のまま、1人あたりの売上を計算しています。",
        noreason > 0, n & "社の値を調整しました。理由が空の行が" & noreason & "つあります。",
        n & "社の値を調整しました。登録用のファイルには、この" & n & "行が出ます。"
    )""", None, {}),
    ],
}

q = lambda n: "'" + n.replace("'", "''") + "'"


def table_tmdl(name):
    src, schema, entity, cols = TABLES[name]
    out = ["table " + q(name), ""]
    for m, e, fmt, o in MEASURES.get(name, []):
        if "\n" in e: out += ["\tmeasure %s = ```" % q(m)] + ["\t\t\t" + l for l in e.split("\n")] + ["\t\t\t```"]
        else: out.append("\tmeasure %s = %s" % (q(m), e))
        if fmt: out.append("\t\tformatString: " + fmt)
        if o.get("hidden"): out.append("\t\tisHidden")
        out.append("")
    for c, t, s, o in cols:
        out += ["\tcolumn " + q(c), "\t\tdataType: " + t]
        if o.get("fmt"): out.append("\t\tformatString: " + o["fmt"])
        if o.get("hidden"): out.append("\t\tisHidden")
        out += ["\t\tsummarizeBy: none", "\t\tsourceColumn: " + s]
        if o.get("sort"): out.append("\t\tsortByColumn: " + q(o["sort"]))
        out.append("")
    out += ["\tpartition %s = entity" % q(name), "\t\tmode: directLake", "\t\tsource", "\t\t\tentityName: " + entity, "\t\t\tschemaName: " + schema, "\t\t\texpressionSource: OneLake_" + src, ""]
    return "\n".join(out)


def main():
    d = os.path.join(OUT, "definition"); shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, "tables"))
    put = lambda p, s: open(os.path.join(OUT, p), "w", encoding="utf-8", newline="\n").write(s)
    put("definition.pbism", '{\n  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",\n  "version": "4.2",\n  "settings": {}\n}\n')
    put("definition/database.tmdl", "database\n\tcompatibilityLevel: 1604\n")
    put("definition/model.tmdl", "model Model\n\tculture: ja-JP\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: ja-JP\n\tdiscourageImplicitMeasures\n\n" + "\n".join("ref table " + q(t) for t in TABLES) + "\n")
    put("definition/expressions.tmdl", "\n".join("expression OneLake_%s =\n\t\tlet\n\t\t    Source = AzureStorage.DataLake(\"https://onelake.dfs.fabric.microsoft.com/{{workspace_id}}/{{%s_id}}\", [HierarchicalNavigation=true])\n\t\tin\n\t\t    Source\n\n\tannotation PBI_IncludeFutureArtifacts = False\n" % (s, s) for s in ("lakehouse", "sqldb")))
    put("definition/relationships.tmdl", "\n".join("relationship %s\n\tfromColumn: %s.%s\n\ttoColumn: %s.%s\n" % ("r%02d" % i, q(a), q(b), q(c), q(e)) for i, (a, b, c, e) in enumerate(RELATIONSHIPS, 1)))
    for i, t in enumerate(TABLES, 1): put("definition/tables/%s.tmdl" % t, table_tmdl(t))
    print("tables", len(TABLES), "measures", sum(map(len, MEASURES.values())), "relationships", len(RELATIONSHIPS))


if __name__ == "__main__": main()
