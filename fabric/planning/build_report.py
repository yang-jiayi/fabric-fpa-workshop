# -*- coding: utf-8 -*-
"""Write the definition (PBIR) of the report 部門別コストレポート. usage: python build_report.py <semantic model id>"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "report"); S = "https://developer.microsoft.com/json-schemas/fabric/item/report/"
GREEN, LIGHT, MID, INK, SUB, LINE = "#117865", "#E3F7EF", "#C0ECDD", "#242424", "#616161", "#D1D1D1"; FONT = "'Yu Gothic UI', 'Segoe UI', sans-serif"; W, H = 1600, 900
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
s_ = lambda v: lit("'%s'" % v); b_ = lambda v: lit("true" if v else "false"); d_ = lambda v: lit("%sD" % v); col_ = lambda c: {"solid": {"color": s_(c)}}
src = lambda e, k="Entity": {"SourceRef": {k: e}}
column = lambda e, p: {"Column": {"Expression": src(e), "Property": p}}
meas = lambda p: {"Measure": {"Expression": src("数字"), "Property": p}}


def proj(f, name=None, active=None):
    kind = next(iter(f)); e, p = f[kind]["Expression"]["SourceRef"]["Entity"], f[kind]["Property"]
    return {"field": f, "queryRef": "%s.%s" % (e, p), "nativeQueryRef": p, **({"displayName": name} if name else {}), **({"active": active} if active is not None else {})}


def visual(name, kind, x, y, w, h, roles=None, title=None, objects=None, sort=None, z=0, box=True, extra=None):
    v = {"visualType": kind, "drillFilterOtherVisuals": True}
    if roles: v["query"] = {"queryState": {r: {"projections": p} for r, p in roles.items()}, **({"sortDefinition": {"sort": sort, "isDefaultSort": False}} if sort else {})}
    if objects: v["objects"] = objects
    c = {"background": [{"properties": {"show": b_(box), "color": col_("#FFFFFF"), "transparency": d_(0)}}], "border": [{"properties": {"show": b_(box), "color": col_(LINE), "radius": d_(6)}}], "visualHeader": [{"properties": {"show": b_(False)}}]}
    if title: c["title"] = [{"properties": {"show": b_(True), "text": s_(title), "fontSize": d_(12), "bold": b_(True), "fontColor": col_(INK), "fontFamily": s_(FONT.replace("'", "''"))}}]
    else: c["title"] = [{"properties": {"show": b_(False)}}]
    v["visualContainerObjects"] = c
    return {"$schema": S + "definition/visualContainer/2.4.0/schema.json", "name": name, "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z}, "visual": v, **(extra or {})}


def text(name, x, y, w, h, runs, z=0):
    v = visual(name, "textbox", x, y, w, h, box=False, z=z); v["visual"]["objects"] = {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": t, "textStyle": {"fontFamily": FONT, "fontSize": "%dpt" % sz, "color": c, **({"fontWeight": "bold"} if b else {})}} for t, sz, c, b in line]} for line in runs]}}]}
    return v


def slicer(name, x, y, w, e, p, label, default=None, z=0):
    o = {"data": [{"properties": {"mode": s_("Dropdown")}}], "header": [{"properties": {"show": b_(True), "text": s_(label), "fontFamily": s_(FONT.replace("'", "''")), "textSize": d_(10), "fontColor": col_(SUB)}}], "items": [{"properties": {"textSize": d_(11), "fontFamily": s_(FONT.replace("'", "''"))}}], "selection": [{"properties": {"selectAllCheckboxEnabled": b_(True), "singleSelect": b_(False)}}]}
    if default: o["general"] = [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": e, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": src("t", "Source"), "Property": p}}], "Values": [[{"Literal": {"Value": "'%s'" % default}}]]}}}]}}}}]
    return visual(name, "slicer", x, y, w, 76, {"Values": [proj(column(e, p), active=True)]}, objects=o, z=z)


def card(name, x, y, w, m, label, z=0):
    o = {"labels": [{"properties": {"fontSize": d_(24), "color": col_(GREEN), "labelDisplayUnits": d_(1), "fontFamily": s_(FONT.replace("'", "''"))}}], "categoryLabels": [{"properties": {"show": b_(True), "fontSize": d_(10), "color": col_(SUB), "fontFamily": s_(FONT.replace("'", "''"))}}]}
    return visual(name, "card", x, y, w, 100, {"Values": [proj(meas(m), label)]}, objects=o, z=z)


def grid_objects(total=True):
    f = s_(FONT.replace("'", "''"))
    return {"columnHeaders": [{"properties": {"backColor": col_(LIGHT), "fontColor": col_(INK), "bold": b_(True), "fontFamily": f, "fontSize": d_(11), "wordWrap": b_(True)}}], "values": [{"properties": {"fontFamily": f, "fontSize": d_(11), "fontColorPrimary": col_(INK), "backColorPrimary": col_("#FFFFFF"), "fontColorSecondary": col_(INK), "backColorSecondary": col_("#FFFFFF")}}],
            "grid": [{"properties": {"gridHorizontal": b_(True), "gridHorizontalColor": col_("#E6E6E6"), "gridVertical": b_(False), "rowPadding": d_(4), "outlineColor": col_(GREEN), "textSize": d_(11)}}], "total": [{"properties": {"totals": b_(total), "fontFamily": f, "backColor": col_(MID), "bold": b_(True)}}]}


# ---------- pages ----------
f_ = s_(FONT.replace("'", "''")); axis = lambda show=True: [{"properties": {"show": b_(show), "fontFamily": f_, "fontSize": d_(10), "labelColor": col_(SUB), "showAxisTitle": b_(False), "gridlineShow": b_(False)}}]
two = {"categoryAxis": axis(), "valueAxis": axis(False), "legend": [{"properties": {"show": b_(True), "position": s_("Top"), "fontFamily": f_, "fontSize": d_(10), "showTitle": b_(False)}}], "labels": [{"properties": {"show": b_(True), "fontFamily": f_, "fontSize": d_(9), "labelDisplayUnits": d_(1), "labelPrecision": lit("0L")}}],
       "dataPoint": [{"properties": {"fill": col_(GREEN)}, "selector": {"metadata": "数字.費用の実績"}}, {"properties": {"fill": col_("#A6A6A6")}, "selector": {"metadata": "数字.費用の予算（実績のある月）"}}]}
A, B, D, R = "費用の実績", "費用の予算（実績のある月）", "費用の差（実績−予算）", "費用の差の割合"
org, grp, acc, kind, year, month = column("組織", "組織"), column("科目", "科目グループ"), column("科目", "科目"), column("組織", "区分"), column("日付", "年度"), column("日付", "月")
mat = grid_objects(); mat["rowHeaders"] = [{"properties": {"fontFamily": f_, "fontSize": d_(11), "fontColor": col_(INK), "backColor": col_("#FFFFFF"), "showExpandCollapseButtons": b_(True)}}]; mat["subTotals"] = [{"properties": {"rowSubtotals": b_(True), "columnSubtotals": b_(False)}}]; mat["columnWidth"] = [{"properties": {"value": d_(w)}, "selector": {"metadata": q}} for q, w in (("組織.組織", 230), ("数字.費用の実績", 135), ("数字.費用の予算（実績のある月）", 135), ("数字.費用の差（実績−予算）", 135), ("数字.費用の差の割合", 135))]
asc = lambda f, d="Ascending": [{"field": f, "direction": d}]
PAGES = [("p1_summary", "部門別の実績と予算", [
    text("t1", 24, 14, 1100, 60, [[("部門別コスト　実績と予算の比較", 18, INK, True)], [("金額は百万円。予算は、実績が締まった月までの分です。差がプラスのときは、予算より多く使っています。", 10, SUB, False)]], 1),
    slicer("s1", 24, 84, 250, "日付", "年度", "年度", "FY27", 2), slicer("s2", 290, 84, 250, "組織", "区分", "区分（間接、直接）", None, 3), slicer("s3", 556, 84, 330, "組織", "組織", "部門", None, 4), slicer("s4", 902, 84, 250, "日付", "月", "月", None, 5),
    card("c1", 24, 172, 270, A, "実績", 6), card("c2", 310, 172, 270, B, "予算（同じ期間）", 7), card("c3", 596, 172, 270, D, "差（実績 − 予算）", 8), card("c4", 882, 172, 270, R, "差の割合", 9),
    visual("m1", "pivotTable", 24, 288, 840, 588, {"Rows": [proj(org, "部門", True), proj(grp, "科目", False)], "Values": [proj(meas(A), "実績"), proj(meas(B), "予算"), proj(meas(D), "差"), proj(meas(R), "差の割合")]}, "部門と科目ごとの比較（＋を押すと、科目が開きます）", mat, z=10),
    visual("b1", "clusteredColumnChart", 880, 288, 696, 286, {"Category": [proj(month, "月", True)], "Y": [proj(meas(A), "実績"), proj(meas(B), "予算")]}, "月ごとの実績と予算", two, asc(month), 11),
    visual("b2", "clusteredBarChart", 880, 590, 696, 286, {"Category": [proj(grp, "科目", True)], "Y": [proj(meas(D), "差")]}, "科目ごとの差（実績 − 予算）", {"categoryAxis": axis(), "valueAxis": axis(False), "labels": [{"properties": {"show": b_(True), "fontFamily": f_, "fontSize": d_(9), "labelDisplayUnits": d_(1)}}], "dataPoint": [{"properties": {"fill": col_(GREEN)}}]}, asc(meas(D), "Descending"), 12)]),
    ("p2_lines", "明細", [
    text("t2", 24, 14, 1100, 60, [[("コスト明細", 18, INK, True)], [("SAPから取り出した想定の明細です。金額は円。", 10, SUB, False)]], 1),
    slicer("s5", 24, 84, 250, "日付", "年度", "年度", None, 2), slicer("s6", 290, 84, 250, "日付", "月", "月", None, 3), slicer("s7", 556, 84, 330, "組織", "組織", "部門", None, 4), slicer("s8", 902, 84, 330, "科目", "科目グループ", "科目", None, 5),
    card("c5", 1248, 76, 156, "明細の件数", "件数", 6), card("c6", 1420, 76, 156, A, "合計（百万円）", 7),
    visual("d1", "tableEx", 24, 188, 1552, 688, {"Values": [proj(column("コスト明細", "日付"), "転記日"), proj(column("コスト明細", "伝票番号"), "伝票番号"), proj(org, "部門"), proj(acc, "科目"), proj(column("コスト明細", "取引先"), "取引先"), proj(column("コスト明細", "摘要"), "摘要"), proj(meas("費用の実績（円）"), "金額（円）")]}, "明細の一覧", grid_objects(), asc(column("コスト明細", "日付"), "Descending"), 8)])]
THEME = {"name": "SampleWorkshop", "dataColors": [GREEN, "#A6A6A6", "#5EB89D", "#616161", "#8FD6C0", "#D1D1D1"], "background": "#FFFFFF", "foreground": INK, "tableAccent": GREEN, "good": GREEN, "neutral": "#A6A6A6", "bad": "#616161", "maximum": GREEN, "center": MID, "minimum": LIGHT,
         "textClasses": {k: {"fontFace": FONT, "color": INK} for k in ("callout", "title", "header", "label")}, "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": "#FAFAFA"}}, "transparency": 0}]}}}}


def main(model_id):
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    def w(p, o): p = os.path.join(OUT, *p.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    w("definition.pbir", {"$schema": S + "definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byConnection": {"connectionString": "semanticmodelid=" + model_id}}})
    w("definition/version.json", {"$schema": S + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    ver = {"visual": "2.4.0", "report": "3.0.0", "page": "2.0.0"}
    w("definition/report.json", {"$schema": S + "definition/report/3.0.0/schema.json", "themeCollection": {"baseTheme": {"name": "CY25SU10", "reportVersionAtImport": ver, "type": "SharedResources"}, "customTheme": {"name": "SampleWorkshop.json", "reportVersionAtImport": ver, "type": "RegisteredResources"}},
      "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY25SU10", "path": "BaseThemes/CY25SU10.json", "type": "BaseTheme"}]}, {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "SampleWorkshop.json", "path": "SampleWorkshop.json", "type": "CustomTheme"}]}],
      "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})
    w("StaticResources/RegisteredResources/SampleWorkshop.json", THEME); w("definition/pages/pages.json", {"$schema": S + "definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [p[0] for p in PAGES], "activePageName": PAGES[0][0]})
    for name, title, vs in PAGES:
        w("definition/pages/%s/page.json" % name, {"$schema": S + "definition/page/2.0.0/schema.json", "name": name, "displayName": title, "displayOption": "FitToPage", "height": H, "width": W})
        for v in vs: w("definition/pages/%s/visuals/%s/visual.json" % (name, v["name"]), v)
    print("pages:", len(PAGES), "visuals:", sum(len(p[2]) for p in PAGES))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "00000000-0000-0000-0000-000000000000")
