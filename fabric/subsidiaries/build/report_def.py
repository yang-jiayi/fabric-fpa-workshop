# -*- coding: utf-8 -*-
"""Write the report definitions (PBIR) of "照合とPL" and "事業別PLのコピー".

usage: python fabric/subsidiaries/build/report_def.py
Colours and font follow Fabric: #117865 (base), #0A5C50 (dark), #E3F7EF, #C0ECDD, greys, Yu Gothic UI.
"""
import json, os, shutil, sys

DEFS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "definitions")
SC = "https://developer.microsoft.com/json-schemas/fabric/item/report/"
BASE, DARK, PALE, SOFT, INK, GREY, LINE = "#117865", "#0A5C50", "#E3F7EF", "#C0ECDD", "#242424", "#616161", "#D1D1D1"
FONT = "Yu Gothic UI"

lit = lambda v: {"expr": {"Literal": {"Value": "true" if v is True else "false" if v is False else "%sD" % v if isinstance(v, (int, float)) else "'%s'" % str(v).replace("'", "''")}}}
color = lambda c: {"solid": {"color": lit(c)}}
prop = lambda **k: [{"properties": {a: b if isinstance(b, dict) else lit(b) for a, b in k.items()}}]
col = lambda t, c: {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
mea = lambda t, m: {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": m}}


def proj(f, label=None):
    k = f.get("Column") or f["Measure"]; t = k["Expression"]["SourceRef"]["Entity"]
    return {"field": f, "queryRef": "%s.%s" % (t, k["Property"]), "nativeQueryRef": label or k["Property"], **({"displayName": label} if label else {})}


def is_in(name, f, values, how="Categorical"):
    """filter: the column is one of the values"""
    k = f["Column"]; t = k["Expression"]["SourceRef"]["Entity"]
    return {"name": name, "field": f, "type": how, "filter": {"Version": 2, "From": [{"Name": "s", "Entity": t, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": k["Property"]}}], "Values": [[{"Literal": {"Value": "'%s'" % v}}] for v in values]}}}]}}


def at_least(name, f, v):
    """filter: the column is v or more"""
    k = f["Column"]; t = k["Expression"]["SourceRef"]["Entity"]
    return {"name": name, "field": f, "type": "Advanced", "filter": {"Version": 2, "From": [{"Name": "s", "Entity": t, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": k["Property"]}}, "Right": {"Literal": {"Value": "%sD" % v}}}}}]}}


def visual(name, kind, x, y, w, h, roles=None, objects=None, title=None, filters=None, sort=None, box=None, alt=None):
    v = {"visualType": kind, "drillFilterOtherVisuals": True}
    if roles:
        v["query"] = {"queryState": {r: {"projections": [p if "queryRef" in p else proj(p) for p in ps]} for r, ps in roles.items()}}
        if sort: v["query"]["sortDefinition"] = {"sort": [{"field": f, "direction": d} for f, d in sort], "isDefaultSort": False}
    if objects: v["objects"] = objects
    vc = {"title": prop(show=True, text=title, fontSize=12, bold=True, fontColor=color(DARK), fontFamily=FONT) if title else prop(show=False), "background": prop(show=box is not None, **({"color": color(box), "transparency": 0} if box else {})), "border": prop(show=False), "visualHeader": prop(show=False)}
    if alt: vc["general"] = prop(altText=alt)
    v["visualContainerObjects"] = vc
    out = {"$schema": SC + "definition/visualContainer/2.4.0/schema.json", "name": name, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": 0}, "visual": v}
    if filters: out["filterConfig"] = {"filters": filters}
    return out


def text(name, x, y, w, h, value, size=12, bold=False, ink=INK):
    runs = [{"textRuns": [{"value": l, "textStyle": {"fontFamily": FONT, "fontSize": "%dpt" % size, "color": ink, **({"fontWeight": "bold"} if bold else {})}}]} for l in value.split("\n")]
    return visual(name, "textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": runs}}]})


def said(name, x, y, w, h, m, size=12, ink=GREY):
    """one text measure, left aligned"""
    return visual(name, "multiRowCard", x, y, w, h, {"Values": [m]}, {"dataLabels": prop(fontSize=size, color=color(ink), fontFamily=FONT), "categoryLabels": prop(show=False), "card": prop(barShow=False, outline="None", cardPadding=0)})


def card(name, x, y, w, h, m, title, size=24):
    return visual(name, "card", x, y, w, h, {"Values": [m]}, {"labels": prop(fontSize=size, color=color(DARK), fontFamily=FONT, labelDisplayUnits=1), "categoryLabels": prop(show=False), "wordWrap": prop(show=True)}, title=title, box=PALE)


HEAD = dict(columnHeaders=prop(fontSize=12, bold=True, fontColor=color(DARK), backColor=color(PALE), fontFamily=FONT, wordWrap=True, autoSizeColumnWidth=True, columnAdjustment="growToFit"))
GRID = dict(grid=prop(gridVertical=False, gridHorizontal=True, gridHorizontalColor=color(LINE), rowPadding=5, outlineColor=color(BASE)))
CELL = dict(values=prop(fontSize=12, fontColorPrimary=color(INK), fontColorSecondary=color(INK), backColorPrimary=color("#FFFFFF"), backColorSecondary=color("#FFFFFF"), fontFamily=FONT, wordWrap=True))


def widths(**k): return [{"properties": {"value": lit(v)}, "selector": {"metadata": m}} for m, v in k.items()]


def table(name, x, y, w, h, cols, title=None, filters=None, sort=None, total=False, width=None, size=12):
    o = {**HEAD, **GRID, "values": prop(fontSize=size, fontColorPrimary=color(INK), fontColorSecondary=color(INK), backColorPrimary=color("#FFFFFF"), backColorSecondary=color("#FFFFFF"), fontFamily=FONT, wordWrap=True), "total": prop(totals=total, label="合計", fontSize=size, bold=True, fontColor=color(DARK), backColor=color(PALE), fontFamily=FONT)}
    if width: o["columnWidth"] = [{"properties": {"value": lit(v)}, "selector": {"metadata": m}} for m, v in width.items()]
    return visual(name, "tableEx", x, y, w, h, {"Values": cols}, o, title, filters, sort)


def matrix(name, x, y, w, h, rows, columns, values, title=None, filters=None, column_total=True, width=None, size=14):
    o = {"columnHeaders": prop(fontSize=12, bold=True, fontColor=color(DARK), backColor=color(PALE), fontFamily=FONT, wordWrap=True, alignment="Center", autoSizeColumnWidth=True, columnAdjustment="growToFit"), "rowHeaders": prop(fontSize=size, fontColor=color(INK), fontFamily=FONT, stepped=True, steppedLayoutIndentation=14, wordWrap=False), **GRID,
         "values": prop(fontSize=size, fontColorPrimary=color(INK), fontColorSecondary=color(INK), backColorPrimary=color("#FFFFFF"), backColorSecondary=color("#FFFFFF"), fontFamily=FONT),
         "subTotals": [{"properties": {"rowSubtotals": lit(True), "columnSubtotals": lit(column_total), "columnSubtotalsLabel": lit("合計"), "rowSubtotalsLabel": lit("合計"), "perRowLevel": lit(True)}}, {"properties": {"levelSubtotalEnabled": lit(False)}, "selector": {"metadata": "科目.区分"}}],
         "columnTotal": prop(fontSize=size, bold=True, backColor=color(PALE), fontColor=color(DARK), fontFamily=FONT), "rowTotal": prop(fontSize=size, bold=True, backColor=color("#FFFFFF"), fontColor=color(INK), fontFamily=FONT)}
    if width: o["columnWidth"] = [{"properties": {"value": lit(v)}, "selector": {"metadata": m}} for m, v in width.items()]
    return visual(name, "pivotTable", x, y, w, h, {"Rows": rows, "Columns": columns, "Values": values}, o, title, filters)


def slicer(name, x, y, w, h, f, default, tiles=True, filters=None):
    k = f["Column"]; pick = is_in("x", f, [default])["filter"]
    o = {"data": prop(mode="Basic" if tiles else "Dropdown"), "selection": prop(singleSelect=True, strictSingleSelect=True), "header": prop(show=False), "items": prop(textSize=12, fontColor=color(DARK), background=color(PALE), fontFamily=FONT, outline="None"),
         "general": [{"properties": {**({"orientation": lit(1)} if tiles else {}), "filter": {"filter": pick}}}]}
    return visual(name, "slicer", x, y, w, h, {"Values": [f]}, o, filters=filters)


def buttons(name, x, y, w, h, f, default, count, filters=None):
    """button slicer, one row; the selected button is green"""
    st = lambda i, **k: {"properties": {a: b if isinstance(b, dict) else lit(b) for a, b in k.items()}, "selector": {"id": i}}
    o = {"layout": prop(orientation=0, rowCount=1, columnCount=count, maxTiles=count, cellPadding=8), "padding": [st("default", paddingSelection="Custom", topMargin=2, bottomMargin=2, leftMargin=4, rightMargin=4)], "selection": prop(singleSelect=True, strictSingleSelect=True), "shapeCustomRectangle": [st("default", tileShape="rectangleRoundedByPixel", rectangleRoundedCurve=4)],
         "fillCustom": [st("default", show=True, fillColor=color(PALE)), st("selection:selected", show=True, fillColor=color(BASE)), st("interaction:hover", show=True, fillColor=color(SOFT))], "outline": [st("default", show=False)], "label": prop(show=False),
         "value": [st("default", fontFamily=FONT, fontSize=12, fontColor=color(DARK), horizontalAlignment="center"), st("selection:selected", fontFamily=FONT, fontSize=12, bold=True, fontColor=color("#FFFFFF"), horizontalAlignment="center")],
         "general": [{"properties": {"filter": {"filter": is_in("x", f, [default])["filter"]}}}]}
    return visual(name, "advancedSlicerVisual", x, y, w, h, {"Values": [f]}, o, filters=filters)


def has(name, f):
    """filter: the measure has a value of 1 or more (the measure itself is not shown)"""
    k = f["Measure"]; t = k["Expression"]["SourceRef"]["Entity"]
    return {"name": name, "field": f, "type": "Advanced", "filter": {"Version": 2, "From": [{"Name": "s", "Entity": t, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2, "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": k["Property"]}}, "Right": {"Literal": {"Value": "1L"}}}}}]}}


NOTE = "金額の単位は百万円です。"
DEC = lambda n: is_in(n, col("月", "年月"), ["2026-12"])


def page_recon():
    big, ks = [at_least("big", col("照合", "差の大きさ"), 1)], [("届いたファイル", "届いたファイル"), ("照合した行", "照合した行"), ("差が1.0以上の行", "差が100万円以上の行"), ("理由が未記入の行", "理由が未記入の行")]
    return [text("title", 24, 6, 1000, 52, "見込みと連結会計の照合（2026年12月）", 20, True, DARK), said("status", 20, 56, 1236, 36, mea("照合", "照合の説明"), 13),
            *[card("k%d" % i, 24 + 312 * i, 100, 296, 92, mea("照合", m), t) for i, (m, t) in enumerate(ks)],
            table("list", 24, 208, 1232, 448, [col("子会社", "子会社"), col("科目", "科目"), mea("照合", "見込み"), mea("照合", "連結会計"), mea("照合", "差"), mea("照合", "理由"), mea("照合", "理由の種類")], filters=big,
                  sort=[(col("子会社", "子会社"), "Ascending"), (col("科目", "科目"), "Ascending")], width={"子会社.子会社": 130, "科目.科目": 200, "照合.見込み": 90, "照合.連結会計": 90, "照合.差": 80, "照合.理由": 430, "照合.理由の種類": 190}, size=13),
            text("note", 24, 668, 1232, 40, NOTE + "差は「見込み − 連結会計」で、画面と同じ小数第1位に丸めてから計算しています。見込みは各社が使った換算レート、連結会計は期中平均レートで換算しています。", 10, ink=GREY)]


def page_pl(title, kind, first, unit):
    P = "連結会計のPL"; only = lambda n: is_in(n, col("子会社", "PLの種類"), [kind])
    return [text("title", 24, 6, 900, 52, title + "（2026年12月）", 20, True, DARK), buttons("company", 24, 58, 420, 54, col("子会社", "子会社"), first, 2, [only("k")]), said("rate_check", 470, 66, 780, 36, mea(P, "配賦率の確認"), 13),
            matrix("pl", 24, 120, 740, 300, [col("科目", "区分"), col("科目", "科目")], [col("事業・BU", "事業・BU")], [proj(mea(P, "PLの金額"), "金額")], "PL", [DEC("m")]),
            visual("bars", "clusteredBarChart", 784, 120, 472, 300, {"Category": [col("事業・BU", "事業・BU")], "Y": [proj(mea(P, "営業利益（変更前）"), "配賦率の変更前"), proj(mea(P, "営業利益"), "今")]},
                   {"legend": prop(show=True, position="Top", fontSize=11, labelColor=color(INK), fontFamily=FONT), "labels": prop(show=True, fontSize=11, color=color(INK), fontFamily=FONT), "categoryAxis": prop(show=True, fontSize=11, labelColor=color(INK), fontFamily=FONT, showAxisTitle=False), "valueAxis": prop(show=False, gridlineShow=False, showAxisTitle=False),
                    "dataPoint": [{"properties": {"fill": color("#B3B0AD")}, "selector": {"metadata": P + ".営業利益（変更前）"}}, {"properties": {"fill": color(BASE)}, "selector": {"metadata": P + ".営業利益"}}]}, unit + "ごとの営業利益", [DEC("m")], [(col("事業・BU", "事業・BU"), "Ascending")]),
            table("effect", 24, 436, 1232, 220, [col("事業・BU", "事業・BU"), proj(mea(P, "変更前の配賦率"), "配賦率（変更前）"), proj(mea(P, "今の配賦率"), "配賦率（今）"), proj(mea(P, "営業利益（変更前）"), "営業利益（変更前）"), proj(mea(P, "営業利益"), "営業利益（今）"), proj(mea(P, "営業利益の変化"), "営業利益の変化")],
                  "共通費の配賦率を直したときの影響", [DEC("m")], [(col("事業・BU", "事業・BU"), "Ascending")], True, {"事業・BU.事業・BU": 260, P + ".変更前の配賦率": 180, P + ".今の配賦率": 180, P + ".営業利益（変更前）": 190, P + ".営業利益": 190, P + ".営業利益の変化": 190}, 13),
            text("note", 24, 668, 1232, 40, NOTE + "共通費は、配賦率で%sに分けています。四捨五入のため、内訳と合計が0.1ずれることがあります。" % unit, 10, ink=GREY)]


def page_new():
    P = "連結会計のPL"
    return [text("title", 24, 6, 1000, 52, "フィリピン社を加えたPL（2026年12月）", 20, True, DARK), said("status", 20, 56, 1236, 36, mea(P, "登録していない科目"), 13),
            table("map", 24, 104, 560, 552, [proj(col("対応表", "現地の科目コード"), "コード"), col("対応表", "現地の科目名"), proj(mea(P, "対応する共通の科目"), "共通の科目"), proj(mea(P, "現地の金額"), "金額")], "フィリピン社の科目と、共通の科目の対応", None, [(col("対応表", "現地の科目コード"), "Ascending")], False,
                  {"対応表.現地の科目コード": 70, "対応表.現地の科目名": 195, P + ".対応する共通の科目": 200, P + ".現地の金額": 75}, 12),
            matrix("five", 604, 104, 652, 552, [col("科目", "区分"), col("科目", "科目")], [col("子会社", "子会社")], [proj(mea(P, "PLの金額"), "金額")], "5社のPL（共通の科目）", [DEC("m")], False, size=13),
            text("note", 24, 668, 1232, 40, NOTE + "フィリピン社には、事業別の内訳がありません。期中平均レート（1ペソ2.52円）で換算しています。", 10, ink=GREY)]


def page_reason():
    T = "差の理由（完成版）"; small = lambda n, x, c, t: visual(n, "card", x, 176, 240, 96, {"Values": [{"field": {"Aggregation": {"Expression": col(T, c), "Function": 0}}, "queryRef": "Sum(%s.%s)" % (T, c), "nativeQueryRef": c}]}, {"labels": prop(fontSize=26, color=color(DARK), fontFamily=FONT, labelDisplayUnits=1), "categoryLabels": prop(show=False)}, t, box=PALE)
    return [text("title", 24, 6, 1200, 52, "予備1　差の理由をたどる", 20, True, DARK), text("ask", 24, 56, 1232, 40, "見込みと連結会計の数字が違うのは、なぜか", 13, ink=GREY),
            slicer("company", 24, 104, 300, 44, col(T, "子会社"), "タイ社", False), slicer("account", 344, 104, 440, 44, col(T, "科目"), "コンサルティング売上", False),
            small("a", 24, "見込み", "見込み"), small("b", 284, "連結会計", "連結会計"), small("c", 544, "差", "差"),
            table("why", 24, 292, 1232, 150, [col(T, "理由"), col(T, "理由の種類"), col(T, "記録した人"), col(T, "記録した日")], "記録されている理由", None, None, False, {T + ".理由": 600, T + ".理由の種類": 220, T + ".記録した人": 230, T + ".記録した日": 140}, 14),
            table("all", 24, 460, 1232, 200, [col(T, "子会社"), col(T, "科目"), col(T, "見込み"), col(T, "連結会計"), col(T, "差"), col(T, "理由"), col(T, "記録した人")], "選んだ会社の、12月の差", None, None, False, None, 12), text("note", 24, 668, 1232, 40, NOTE + "セッション5で使う、事前に用意した答えです。", 10, ink=GREY)]


def page_change():
    C, A = "組織変更", "担当の割り当て"; ks = [("来年度の予算（百万円）", "来年度の予算（百万円）"), ("今年度の見込み（百万円）", "今年度の見込み（百万円）"), ("入力する人と承認する人", "入力する人、承認する人（名）"), ("帳票の数", "帳票（種類）"), ("見える範囲を直す人", "見える範囲（名）")]
    return [text("title", 24, 6, 1200, 52, "予備2　組織変更で直すものをたどる", 20, True, DARK), slicer("change", 24, 60, 700, 44, col("組織変更の一覧", "組織変更"), "統合：採用、人材開発 → タレントマネジメント", False), said("when", 744, 62, 500, 40, mea(C, "いつから変わるか"), 14, DARK),
            *[card("k%d" % i, 24 + 249 * i, 116, 236, 92, mea(C, m), t, 22) for i, (m, t) in enumerate(ks)],
            table("budget", 24, 224, 392, 200, [proj(col("来年度の予算", "予算の部門"), "部門"), proj(mea(C, "来年度の予算（百万円）"), "金額")], "来年度の予算", None, None, True, None, 13),
            table("forecast", 24, 440, 392, 216, [proj(col("今年度の見込み", "見込みの部門"), "部門"), proj(mea(C, "今年度の見込み（百万円）"), "金額")], "今年度の見込み", None, None, True, None, 13),
            table("people", 432, 224, 440, 432, [proj(col(A, "立場"), "担当者"), col(A, "役割"), col(A, "見える範囲")], "入力する人、承認する人と、見える範囲", [has("n", mea(C, "入力する人と承認する人"))], [(col(A, "立場"), "Ascending")], False, {A + ".立場": 210, A + ".役割": 80, A + ".見える範囲": 130}, 13),
            table("reports", 888, 224, 368, 432, [col("帳票と部門", "帳票")], "部門が載る帳票", [has("n", mea(C, "帳票の数"))], None, False, {"帳票と部門.帳票": 350}, 13), text("note", 24, 668, 1232, 40, "過去の実績は、新旧の対応表をもとに、新しい部門で集計し直します（予備3）。", 10, ink=GREY)]


def page_old_new():
    C = "組織変更"; fy = lambda n: is_in(n, col("月", "年度"), ["FY27"])
    def m(name, x, c, me, t):
        v = matrix(name, x, 116, 608, 540, [col("月", "年月")], [col(C, c)], [proj(mea(C, me), "金額")], t, [fy("y")], size=13); v["visual"]["objects"]["subTotals"] = prop(rowSubtotals=True, columnSubtotals=True, rowSubtotalsLabel="合計", columnSubtotalsLabel="合計"); return v
    return [text("title", 24, 6, 1200, 52, "予備3　過去の実績を、新しい組織で集計し直す", 20, True, DARK), slicer("change", 24, 60, 700, 44, col("組織変更の一覧", "組織変更"), "統合：採用、人材開発 → タレントマネジメント", False), said("when", 744, 62, 500, 40, mea(C, "いつから変わるか"), 14, DARK),
            m("old", 24, "元の部門", "費用（変更前の組織）", "変更前の組織で見る"), m("new", 648, "新しい部門", "費用（変更後の組織）", "変更後の組織で見る"),
            text("note", 24, 668, 1232, 40, NOTE + "新旧の対応と割合をもとに計算しています。どちらで集計しても、合計は同じです。", 10, ink=GREY)]


def page_kpi():
    K = "KPIの調整"
    return [text("title", 24, 6, 1200, 52, "KPIの調整（2026年12月）", 20, True, DARK), said("status", 20, 56, 1236, 36, mea(K, "KPIの説明"), 13),
            table("t", 24, 104, 1232, 306, [col("子会社", "子会社"), col(K, "数え方"), mea(K, "報告の値"), mea(K, "調整後の値"), mea(K, "調整の理由"), proj(mea(K, "KPIの会社の売上"), "12月の売上"), mea(K, "1人あたり売上（調整前）"), mea(K, "1人あたり売上（調整後）")], "FTE（働く時間で換算した人数）", [DEC("m"), is_in("k", col(K, "KPI"), ["FTE"])], [(col("子会社", "子会社"), "Ascending")], False,
                  {"子会社.子会社": 124, K + ".数え方": 258, K + ".報告の値": 84, K + ".調整後の値": 92, K + ".調整の理由": 320, K + ".KPIの会社の売上": 92, K + ".1人あたり売上（調整前）": 114, K + ".1人あたり売上（調整後）": 114}, 13),
            visual("c", "clusteredColumnChart", 24, 424, 1232, 236, {"Category": [col("子会社", "子会社")], "Y": [proj(mea(K, "1人あたり売上（調整前）"), "調整前"), proj(mea(K, "1人あたり売上（調整後）"), "調整後")]},
                   {"legend": prop(show=True, position="Top", fontSize=11, labelColor=color(INK), fontFamily=FONT), "labels": prop(show=True, fontSize=11, color=color(INK), fontFamily=FONT), "categoryAxis": prop(show=True, fontSize=12, labelColor=color(INK), fontFamily=FONT, showAxisTitle=False), "valueAxis": prop(show=False, gridlineShow=False, showAxisTitle=False),
                    "dataPoint": [{"properties": {"fill": color("#B3B0AD")}, "selector": {"metadata": K + ".1人あたり売上（調整前）"}}, {"properties": {"fill": color(BASE)}, "selector": {"metadata": K + ".1人あたり売上（調整後）"}}]}, "1人あたりの売上（12月、百万円）", [DEC("m"), is_in("k", col(K, "KPI"), ["FTE"])], [(col("子会社", "子会社"), "Ascending")]),
            text("note", 24, 668, 1232, 40, NOTE + "調整後の値は、所定労働時間で換算し、外注の人を含めません。売上は、取り込んだ連結会計の数字です。", 10, ink=GREY)]


def page_copy():
    """The PL page once more, for showing a change of the form on the day. The rows of its PL are measures, so a row can be added and moved on the screen."""
    P = "連結会計のPL"; vs = page_pl("事業別PL", "事業別PL", "マレーシア社", "事業"); i = [v["name"] for v in vs].index("pl")
    m = matrix("pl", 24, 120, 740, 300, [], [col("事業・BU", "事業・BU")], [mea(P, "売上"), mea(P, "直接費"), mea(P, "共通費"), mea(P, "営業利益"), proj(mea(P, "今の配賦率"), "配賦率")], "PL", [DEC("m")])
    del m["visual"]["query"]["queryState"]["Rows"]; o = m["visual"]["objects"]; o["values"][0]["properties"]["valuesOnRow"] = lit(True); o["subTotals"] = o["subTotals"][:1]; vs[i] = m
    return vs


QUIET = {"p5_reason": [("p5_account", "p5_all")]}  # the account list must not filter "all lines of the company"
PAGES = [("p1_recon", "照合", page_recon()), ("p2_segment", "事業別PL", page_pl("事業別PL", "事業別PL", "マレーシア社", "事業")), ("p3_bu", "BU別PL", page_pl("BU別PL", "BU別PL", "インドネシア社", "BU")), ("p4_new", "フィリピン社のPL", page_new()), ("p8_kpi", "KPI", page_kpi()),
         ("p5_reason", "予備1 差の理由", page_reason()), ("p6_change", "予備2 組織変更", page_change()), ("p7_oldnew", "予備3 新旧の組織", page_old_new())]
COPY = [("p2_segment", "事業別PL", page_copy())]
REPORTS = {"照合とPL": ("{{model_id}}", PAGES), "事業別PLのコピー": ("{{model_copy_id}}", COPY)}   # name: (semantic model, pages)

THEME = {"name": "SampleWorkshop", "dataColors": [BASE, "#8A8886", DARK, "#2AAC94", "#B3B0AD", SOFT, "#605E5C", PALE], "background": "#FFFFFF", "foreground": INK, "tableAccent": BASE, "good": BASE, "neutral": "#8A8886", "bad": "#605E5C",
         "textClasses": {k: {"fontFace": FONT, "color": INK} for k in ("label", "title", "header", "callout")}, "visualStyles": {"*": {"*": {"*": [{"fontFamily": FONT}]}}}}


def write(name, model, pages):
    out = os.path.join(DEFS, name + ".Report"); shutil.rmtree(out, ignore_errors=True)
    def put(p, o):
        f = os.path.join(out, p); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
    put("definition.pbir", {"$schema": SC + "definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byConnection": {"connectionString": "semanticmodelid=" + model}}})
    put("definition/version.json", {"$schema": SC + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    put("definition/report.json", {"$schema": SC + "definition/report/2.0.0/schema.json", "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.59", "type": "SharedResources"}, "customTheme": {"name": "SampleWorkshop.json", "reportVersionAtImport": "5.59", "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]}, {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "SampleWorkshop.json", "path": "SampleWorkshop.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True}, "objects": {"outspacePane": prop(expanded=False, visible=False)}})
    put("StaticResources/RegisteredResources/SampleWorkshop.json", THEME)
    put("definition/pages/pages.json", {"$schema": SC + "definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [p for p, *_ in pages], "activePageName": pages[0][0]})
    n = 0
    for p, title, visuals in pages:
        put("definition/pages/%s/page.json" % p, {"$schema": SC + "definition/page/2.0.0/schema.json", "name": p, "displayName": title, "displayOption": "FitToPage", "height": 720, "width": 1280, "objects": {"background": prop(color=color("#FFFFFF"), transparency=0), "outspace": prop(color=color("#FAFAFA"), transparency=0)}, **({"visualInteractions": [{"source": a, "target": b, "type": "NoFilter"} for a, b in QUIET[p]]} if p in QUIET else {})})
        for i, v in enumerate(visuals):
            v["position"]["z"] = v["position"]["tabOrder"] = (i + 1) * 100; v["name"] = "%s_%s" % (p[:2], v["name"]); put("definition/pages/%s/visuals/%s/visual.json" % (p, v["name"]), v); n += 1
    print(name, "pages", len(pages), "visuals", n)


def main():
    for name, (model, pages) in REPORTS.items(): write(name, model, pages)


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")     # the Japanese names must not stop it when the output goes to a file or to another command
    main()
