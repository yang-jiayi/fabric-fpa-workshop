# -*- coding: utf-8 -*-
"""Write the definition of the plan 計画シート (all sheets) from short descriptions.

The ids of model columns and measures in a plan definition are xxh3_64("Table[Column]") as decimal text. Ids of inputs are
free, so they are derived from their names here. What people type is not part of a definition: it belongs to the ids of the
visual and of the input. A new RUN gives new ids, so every input starts again from its default measure (see reset.py).

usage: python build_plan.py <semantic model id> [name] [output folder] [state] [run]        (needs: pip install xxhash)
states: s2 = start of session 2, s3 = start of session 3, dec = after December is closed, site = after the sites have typed, budget = after the budget of the next year is settled, end = 案2 applied
"""
import copy, json, os, re, shutil, sys, uuid
import xxhash

HERE = os.path.dirname(os.path.abspath(__file__)); BASE = json.load(open(os.path.join(HERE, "plan_base.json"), encoding="utf-8")); S = "https://developer.microsoft.com/json-schemas/fabric/item/plan/definition/"
WORKSPACE = "〈ワークスペースのID〉"; MODEL = "sm_sample_cost_plan"; FONT = "'Yu Gothic UI', 'Segoe UI', sans-serif"
uid = lambda *k: str(uuid.uuid5(uuid.UUID("7a1d2c34-0000-4000-8000-000000000002"), "/".join(k)))
hid = lambda key: str(xxhash.xxh3_64(key.encode("utf-8")).intdigest())
STATE, RUN = "s2", "1"
NOV, DEC = "2026-11-30T00:00:00.000Z", "2026-12-31T00:00:00.000Z"
# state: (closed until, version of the model that gives the first values of the support departments, of the sites, of the subsidiaries, of the budget of the next year)
STATES = {"s2": (NOV, "前回", "前回", "前回", "1st"), "s3": (NOV, "今回", "前回", "前回", "1st"), "dec": (DEC, "今回", "前回", "今回", "1st"), "site": (DEC, "今回", "最後_基準", "今回", "1st"), "budget": (DEC, "今回", "最後_基準", "今回", "2nd"), "end": (DEC, "最後", "最後", "今回", "1st")}
# 年 > 月 (2026 > 4月): under a fiscal year, the engine reads 1月 of FY27 as January 2026. A month label with letters between numbers (2026年4月) stops the engine.
YEAR, MONTH = ("日付", "年"), ("日付", "月"); PERIODS = [("年", "$YYYY$", "Year"), ("月", "$M$月", "Month")]; UNIT = {c: i for c, _, i in PERIODS}
YEARS = ("4512897010560567990", "9395905095711012841")  # ids of the column members 2026 and 2027, taken from an exported definition


def ref(sheet, name): return sheet.key(name) if name in sheet.made else hid("数字[%s]" % sheet.source.get(name, name))
def visual_of(sheet_name): return uid("visual", sheet_name, STATE, RUN)


def dim(t, c, bucket, order, dtype="String"):
    k = "%s[%s]" % (t, c)
    return {"bucketId": bucket, "columnName": c, "columnType": "Column", "contents": "", "dataRoleType": "Grouping", "dataType": dtype, "formatString": "", "id": k, "isFlatHierarchy": False, "name": c, "order": order, "sourceId": k, "sourceType": "PowerBI", "tableName": t}


def measure(name, order, label=None, fmt="#,0.0"):
    k = "数字[%s]" % name
    return {"bucketId": "ameasure", "columnName": name, "columnType": "Measure", "contents": "", "customName": label or name, "customSource": True, "dataRoleType": "Measure", "dataType": "Double", "distinctValueCount": 1, "formatString": fmt, "id": k, "isFlatHierarchy": False, "measureGuid": hid(k), "name": name, "order": order, "sourceId": k, "sourceType": "PowerBI", "tableName": "数字"}


def where(sheet, t, c, values):
    """A filter card that keeps only the given values."""
    k = "%s[%s]" % (t, c)
    return {"bucketId": "Category", "configuration": {"filterMode": "basic", "filterOperator": "is", "hide": False, "isExpanded": False, "isSliderAndChartsEnabled": True, "locked": False, "measureFilter": {"maxValue": None, "minValue": None}, "measureSearch": True, "name": c, "paneWidth": 200, "selectAll": True, "selectAllState": "UNSELECTED", "sheetDataItemAggregationType": "sum", "singleSelect": False,
              "sort": [{"columnId": k, "columnName": c, "columnType": "Column", "direction": "ASC", "id": k}], "toolBarTrigger": False, "topN": {"displayOthers": True, "otherLabel": "Others", "rankMeasure": "", "rankMeasureLabel": "", "rankMode": "TOP", "rankType": "value", "rankValue": 5}, "visualType": "FACET"},
            "filter": [{"columnDataType": ["String"], "columnIds": [k], "columnNames": [c], "columnType": ["Column"], "dataType": ["string"], "filterType": "VALUES", "sourceType": ["PowerBI"], "tableNames": [t], "valuesFilter": [{"id": [v], "label": [v]} for v in values], "valuesFilterApplicationType": "include"}],
            "filterLevel": "visual", "id": "filter_" + hid(sheet + k)[:13], "pivotAssignments": [{**dim(t, c, "Category", 0), "isHierarchyItemInMeasure": False}], "position": "RIGHT"}


# ---------- columns ----------
class Col:
    """One series of a sheet. rows / cols: how the totals of the rows and of the year are made"""
    def __init__(self, name, make, rows="Sum", cols="Sum", width=None, hidden=False, decimals=None): self.pivot = None; self.name, self.make, self.rows, self.cols, self.width, self.hidden, self.decimals = name, make, rows, cols, width, hidden, decimals


def model(name, label=None, **k):
    return Col(label or name, None, **{"hidden": False, **k}), name


def link(label, sheet_name, series, **k):
    """A series that is maintained in another sheet of this plan."""
    v = visual_of(sheet_name); s = hid(v + series)
    pivot = lambda sheet, i: {"aggregationType": "sum", "bucketId": "ameasure", "columnName": series, "columnType": "Column", "contents": None, "customName": label, "customSource": True, "dataRoleType": "Measure", "dataType": "Double", "distinctValueCount": None, "formatString": None, "id": s, "isFlatHierarchy": False, "measureGuid": sheet.key(label), "name": label, "order": i, "sourceId": s, "sourceType": "Visual", "tableName": sheet_name, "visualId": v}
    c = Col(label, lambda sheet: wrap(sheet, label, {"Native": {"measure_role": "ACMeasure"}}, 6), **{"rows": None, "hidden": True, **k}); c.pivot = pivot; return c


def wrap(sheet, name, kind, io, data="Number", ctx=10, desc=""):
    g = sheet.key(name); return {"boundToFilterContext": ctx, "columnMeta": {"data_type": data, "description": desc, "id": g, "label": name, "measure_type": kind}, "dataInputType": io, "description": None, "measureGuid": g, "name": name, "visualId": sheet.visual}


def text_to_ids(sheet, text):
    """{name} -> the id of a series, {年度.name} -> its total of the 12 months"""
    def f(m):
        r = "M_" + ref(sheet, m[2]); return "(" + " + ".join("C_%s.%s" % (y, r) for y in YEARS) + ")" if m[1] else r
    return re.sub(r"\{(年度\.)?([^}]+)\}", f, text)


def forecast(name, closed, default=None, text=None, start="2026-04-01", end="2027-03-31", till=None, **k):
    """Closed months show the measure closed; the other months take an input (default = its first value) or a formula."""
    def make(s):
        epoch = {"2026-04-01": 1774969200, "2027-03-31": 1806451200, "2024-04-01": 1711897200}
        op = {"Formula": text_to_ids(s, text)} if text else {"DataInput": {"Measure": ref(s, default)}} if default else {"DataInput": "None"}
        return wrap(s, name, {"Forecast": {"auto_close_forecast_settings": None, "bound_to_filter_context": True, "closed_period_config": {"method": {"LinkToMeasure": ref(s, closed)}}, "closed_period_till": till or STATES[STATE][0], "disable_write_access": False,
                    "edit_config": {"aggregate_total": None, "allow_input": "ReadAndEdit", "number_column_metadata": {"default_value": None, "distribute_parent_value_to_children": True, "max_value": None, "min_value": None}, "on_change_formula": None}, "forecast_allowed_user_permissions": True,
                    "forecast_period": {"end": end + "T00:00:00.000Z", "end_utc": epoch[end], "start": start + "T00:00:00.000Z", "start_utc": epoch[start]}, "forecast_value_display": "Actual", "forecast_version": 1, "open_period_config": {"method": op}}}, 6)
    return Col(name, make, **k)


def calc(name, text, **k): return Col(name, lambda s: wrap(s, name, {"Formula": {"formula": text_to_ids(s, text)}}, 6, ctx=20), **{"rows": "Formula", **k})      # in every month
def total(name, text, **k): return Col(name, lambda s: wrap(s, name, {"VisualColumn": {"Formula": {"formula": text_to_ids(s, text)}}}, 6, ctx=20), **{"rows": "Formula", **k})  # once, right of the months


def number(name, default=None, once=False, **k):
    def make(s):
        d = {"DataInput": {"allow_input": "ReadAndEdit", "bound_to_filter_context": True, "column_type": {"Number": {"default_value": {"Measure": ref(s, default)} if default else None, "distribute_parent_value_to_children": True, "max_value": None, "min_value": None}}, "disable_write_access": False, "id": "", "on_change_formula": "", "title": name}}
        return wrap(s, name, {"VisualColumn": d} if once else d, 6)
    return Col(name, make, **k)


def entry(name, kind, body, io, on_change="", **k):
    return Col(name, lambda s: wrap(s, name, {"VisualColumn": {"DataInput": {"allow_input": "ReadAndEdit", "bound_to_filter_context": True, "column_type": {kind: body}, "disable_write_access": False, "id": "", "on_change_formula": text_to_ids(s, on_change), "title": name}}}, io, "Text"), **{"rows": "None", "cols": "None", **k})


def text_entry(name, **k): return entry(name, "ShortText", {"allow_entry_on_totals_or_subtotals": False, "default_value": None, "field_validation": "AnyValue", "maximum_length": None, "minimum_length": None, "prevent_null": False, "roll_up_delimiter": ","}, 1, **k)


def select(name, options, on_change="", totals=True, **k):
    o = [{"color": c, "display_name": n, "icon": "circle-fill", "order": i + 1, "value": "custom_select_" + uid(name, n)[:8]} for i, (n, c) in enumerate(options)]
    return entry(name, "SingleSelect", {"advanced": None, "allow_entry_on_totals_or_subtotals": totals, "allow_user_to_add_new_option": False, "default_value": None, "icon_position": "left", "option_style": "Chip", "options": o, "options_source": {"Static": o}, "prevent_null": None}, 2, on_change, **{"rows": None, "cols": None, **k})


def min_max(name, target, high, low=0):
    """An input rule: low (number) <= target <= high (measure)"""
    t = "2026-12-24T00:00:00"
    return lambda s: {"columns": "All", "created_at": t, "created_by": {"email": "", "id": ""}, "id": "1", "is_disabled": False, "is_updated": False, "measures": {"SelectedMeasures": [ref(s, target)]}, "name": name, "rows": "All", "rule_id": "1",
                      "rule_type": {"MinMax": {"max": {"Measure": {"is_exclusive": False, "measure": ref(s, high)}}, "min": {"Static": {"is_exclusive": False, "value": low}}}}, "updated_at": t, "updated_by": {"email": "", "name": ""}}


class Sheet:
    def __init__(self, name, rows, cols, series, filters, note="", rules=(), approval=(), in_rows=False, decimals=1, label=150, width=64, total_label=None, year_total=False, open_years=YEARS, scenarios=()):
        self.name = name; self.scenarios = scenarios; self.id = uid("sheet", name); self.visual = visual_of(name); self.key = lambda n: hid(self.visual + n); b = copy.deepcopy(BASE["properties"]); v = b["visualState"]; k = lambda t, c: "%s[%s]" % (t, c)
        native = [(c[0], c[1]) for c in series if isinstance(c, tuple)]; own = [c for c in series if not isinstance(c, tuple)]; self.made = {c.name for c in own}; self.source = {c.name: n for c, n in native}; ids = lambda c, src=None: hid("数字[%s]" % src) if src else self.key(c.name); full = [(c, src) for c, src in native] + [(c, None) for c in own]
        self.columns = [{"boundToFilterContext": 10, "columnMeta": {"data_type": "Number", "description": None, "id": ids(c, n), "label": c.name, "measure_type": {"Native": {"measure_role": "ACMeasure"}}, "name": c.name}, "dataInputType": 6, "description": None, "measureGuid": ids(c, n), "name": c.name, "visualId": self.visual} for c, n in native] + [c.make(self) for c in own]
        b["pivotAssignments"] = [dim(*r, "rows", i) for i, r in enumerate(rows)] + [dim(*c, "columns", i) for i, c in enumerate(cols)] + [measure(n, i, c.name) for i, (c, n) in enumerate(native)] + [c.pivot(self, len(native) + i) for i, c in enumerate(c for c in own if c.pivot)]
        b["superFilterAssignments"] = [where(name, *f) for f in filters]; v["embeddedSuperFilter"] = {"superFilterAssignments": copy.deepcopy(b["superFilterAssignments"])}
        v["rowDimensions"] = [{"externalKey": k(*r), "id": hid(k(*r)), "isNative": True, "label": r[1]} for r in rows]
        v["columnDimensions"] = [{"externalKey": k(*c), "id": hid(k(*c)), "isTimeDimension": c[1] in UNIT, "label": c[1], "timeIntervalUnit": UNIT.get(c[1])} for c in cols]
        order = [c if not isinstance(c, tuple) else c[0] for c in series]; v["manage_measures"] = sorted(({"id": ids(c, n), "label": c.name, "order": order.index(c), "visible": not c.hidden} for c, n in full), key=lambda m: m["order"])
        v["aggregation_config"]["measure_aggregation"] = {ids(c): {"column": c.cols, "row": c.rows} for c in own if c.rows}
        v["measureAttributes"] = {ids(c, n): {"width": c.width or width} for c, n in full if not c.hidden}
        if in_rows: v["layout"] = {"layout_type": "Hierarchy", "measure_layout": "Rows"}  # nothing for the normal layout: "Default" is shown, but the export to Excel stops
        v["page_config"] = {"column_break": None, "pagination_type": None, "view": "Browser"}
        v["globalStyles"]["fontFamily"] = FONT; v["numberFormatting"]["scalingFactor"] = "none"; v["numberFormatting"]["noOfDecimal"] = decimals
        places = [(ids(c, n), c.decimals) for c, n in full if c.decimals is not None and not c.hidden]
        if places: v["formatConfig"] = {"__lastHouseKeepedSize": 0, "formatSize": len(places), "measure": {g: [{"format": {"11": d}, "order": i}] for i, (g, d) in enumerate(places)}, **{k: {} for k in ("cell", "column", "columnDimension", "columnHierarchy", "labelCellGroup", "row", "rowDimension", "rowGroup", "rowMemberInDimension")}}  # without the empty parts, the export to Excel stops
        v["totals_config"] = {"column_grand_total": "Right" if year_total else None, "column_sub_total": None, "freeze_total": False, "row_grand_total": "Top" if total_label else None, "row_sub_total": "Top"}; v["totalDisplayConfig"]["totalCustomTitle"]["columnGrandTotalTitle"] = "年度"
        if rules: v["data_input_rules"] = [r(self) for r in rules]
        if approval: v["approval_config"] = {"approval_meta": [{"approval_type": "Email", "calc_measure_id": self.key(a)} for a in approval], "email_notification": {"notify_approver": False, "notify_submitter": False}, "should_reset_on_reject": True}
        v["columnExpandCollapse"] = {"columnExpandCollapse": {y: {"expanded": True} for y in open_years}, "expandColumnToLastLevel": False}; v["layoutSizes"].update(labelWidth=label, tableWidth=width); v["totalDisplayConfig"]["totalCustomTitle"]["grandTotalTitle"] = total_label or "合計"
        v["fiscal_config"] = {"month": "January", "year_convention": "Prior"}; v["chartCustomTitle"]["customTitle"]["elements"][0]["content"] = '<p><span style="font-size: 16px;"><strong>%s</strong></span><span style="font-size: 12px;">　%s</span></p>' % (name, note); self.properties = b

    def parts(self):
        p = "sheets/%s/" % self.id; q = p + "visuals/%s/" % self.visual
        return {p + "sheet.json": BASE["sheet"], p + "commentSettings.json": {**BASE["comments"], "recordGuid": uid("comments", self.name)}, q + "dataInput.json": {"$schema": S + "Planning/DataInput/1.0.0/schema.json", "columns": self.columns}, q + "writeback.json": {"$schema": S + "Planning/Writeback/1.0.0/schema.json"},
                q + "properties.json": {"$schema": S + "Planning/Properties/1.0.0/schema.json", "eventTriggers": [], "properties": self.properties},
                **({q + "scenarios.json": {"$schema": S + "planning/scenarios/1.0.0/schema.json", "scenarios": [{"name": n, "status": "ACTIVE", "autoWritebackEnabled": "INACTIVE", "meta": {"measureIds": [self.key(m) for m in ms], "scenarioGuid": uid("scenario", self.name, n, RUN), "order": i}} for i, (n, ms) in enumerate(self.scenarios)]}} if self.scenarios else {})}


def plan(name, model_id, sheets):
    pp = copy.deepcopy(BASE["plan"]); pp["properties"]["timeIntervalMapping"] = [{"columnId": "日付[%s]" % c, "columnName": c, "pattern": p, "tableName": "日付", "timeInterval": i} for c, p, i in PERIODS]
    d = {"$schema": S + "Definition/1.0.0/schema.json", "cube": {"partitionRefIds": []}, "sheets": [{"displayName": s.name, "isHidden": False, "recordGuid": s.id, "sheetType": "PLANNING", "workloadItemEntityVisuals": [{"isEmbedded": False, "visualId": s.visual, "visualType": "PLANNING"}]} for s in sheets],
         "semanticModelReference": {"directLakeMode": False, "directQueryMode": False, "recordGuid": uid("model"), "semanticModelId": model_id, "semanticModelName": MODEL, "semanticModelWorkspaceId": WORKSPACE, "semanticModelWorkspaceName": "〈ワークスペースの名前〉", "sourceType": "WORKLOAD"}, "workloadItemName": name}
    out = {"definition.json": d, "planProperties.json": pp, "connectedPlanning/infobridge.json": {"$schema": S + "ConnectedPlanning/Infobridge/1.0.0/schema.json", "linkedQueries": [], "queryGroups": [], "sources": []},
           "cube/cube.json": {"$schema": S + "cube/1.0.0/schema.json", "cubePartitionMeasureDataInputColumnMappings": [], "cubePartitionMeasureMappings": [], "cubePartitionMeasures": [], "cubePartitions": []}}
    for s in sheets: out.update(s.parts())
    return out


# ---------- sheets ----------
GREY, GREEN, ORANGE = "#E0E0E0", "#C0ECDD", "#FBD9C5"; FY27 = ("日付", "年度", ["FY27"]); kind = lambda *v: ("組織", "区分", list(v)); ORG, ITEM = ("組織", "組織"), ("科目", "科目グループ"); hide = dict(hidden=True)


def status(totals=True):
    """The two columns of the workflow. Submitting asks the planning team to check; sending back also changes the first column."""
    return [select("提出状況", [("入力中", GREY), ("提出", GREEN), ("差し戻し", ORANGE)], "IF(THIS == '提出', SETVALUE({確認状況}, '確認待ち'), '')", totals, width=88), select("確認状況", [("確認待ち", GREY), ("承認", GREEN), ("差し戻し", ORANGE)], "IF(THIS == '差し戻し', SETVALUE({提出状況}, '差し戻し'), '')", totals, width=88)]


KIND = ("組織", "利益の区分")  # also a row of every sheet that is linked into 全社の着地見込み: linked sheets must have all dimensions of the target


def sheets(trial=False):
    _, vp, vs, vb, vn = STATES[STATE]; vs = "今回" if vs == "最後_基準" else vs; till = lambda n, text: "IF({要員数}.CLOSEDPERIOD, {%s_実績}, %s)" % (n, text)
    items = ["要員数", "中途採用", "稼働率（％）", "単価", "1人あたり人件費", "売上（自社の要員）", "売上（外注）", "人件費", "外注費", "プロジェクト経費", "利益"]; ver, n0 = vs, dict(rows="Sum", decimals=0)
    pv = "間接費用_" + vp; year = [total("年度見込み", "{年度.見込み}", width=104), total("前回の見込み", "{年度.前回}", width=118), total("前回との差", "ROUND({年度見込み} - {前回の見込み}, 1) + 0", width=104), total("年度予算", "{年度.予算}", width=90), total("予算との差", "ROUND({年度見込み} - {年度予算}, 1) + 0", width=104)]
    hq = Sheet("間接部門見込み", [KIND, ORG, ITEM], [YEAR, MONTH], [model("間接費用_実績", **hide), model("費用の予算", "予算", **hide), model("間接費用_前回", "前回", **hide), model("入力の上限", **hide)] + ([model(pv, **hide)] if vp != "前回" else []) + [forecast("見込み", "間接費用_実績", pv), total("年度見込み", "{年度.見込み}", width=104), total("前回との差", "ROUND({年度見込み} - {年度.前回}, 1) + 0", width=104), total("年度予算", "{年度.予算}", width=90), total("予算との差", "ROUND({年度見込み} - {年度予算}, 1) + 0", width=104),
        text_entry("増減の理由", width=200)] + status(),
        [FY27, kind("間接")], "単位：百万円。4〜11月は実績で、変更できません。12〜3月の見込みを入力します。", [min_max("入力できる範囲（0〜月の予算の8倍）", "見込み", "入力の上限")], label=158, width=63)
    site = Sheet("月次見込み", [KIND, ORG], [YEAR, MONTH], [model(n + "_実績", **hide) for n in items] + [model("%s_%s" % (n, ver), **hide) for n in items if n not in ("売上（自社の要員）", "人件費", "プロジェクト経費", "利益")] + [
        forecast("要員数", "要員数_実績", "要員数_" + ver, cols="Average", decimals=0), forecast("中途採用", "中途採用_実績", "中途採用_" + ver, decimals=0), forecast("稼働率（％）", "稼働率（％）_実績", "稼働率（％）_" + ver, rows="None", cols="Average", decimals=1),
        calc("単価", till("単価", "{単価_%s}" % ver), rows="None", cols="Average", decimals=2), calc("1人あたり人件費", till("1人あたり人件費", "{1人あたり人件費_%s}" % ver), rows="None", cols="Average", decimals=3),
        calc("売上（自社の要員）", till("売上（自社の要員）", "ROUND({要員数} * {稼働率（％）} / 100 * {単価}, 0)"), **n0), calc("売上（外注）", till("売上（外注）", "{売上（外注）_%s}" % ver), **n0), calc("人件費", till("人件費", "ROUND({要員数} * {1人あたり人件費}, 0)"), **n0),
        calc("外注費", till("外注費", "{外注費_%s}" % ver), **n0), calc("プロジェクト経費", till("プロジェクト経費", "ROUND({売上（自社の要員）} * 0.016, 0)"), **n0), calc("利益", "{売上（自社の要員）} + {売上（外注）} - {人件費} - {外注費} - {プロジェクト経費}", **n0)],
        [FY27, kind("拠点")], "金額の単位：百万円。要員数、中途採用、稼働率を入力すると、売上、費用、利益を計算します。", in_rows=True, label=190, year_total=True, scenarios=[("案1", ("要員数", "中途採用", "稼働率（％）")), ("案2", ("要員数", "中途採用", "稼働率（％）"))] if trial else ())
    bu = Sheet("直接部門見込み", [KIND, ORG], [YEAR, MONTH], [model("直接費用_実績", **hide), model("費用の予算", "予算", **hide), model("直接費用_前回", "前回", **hide), forecast("見込み", "直接費用_実績", "直接費用_前回")] + year, [FY27, kind("直接")], "単位：百万円。4〜11月は実績で、変更できません。", label=190)
    sv, loc, l0 = vb, ["売上", "直接費", "共通費"], dict(rows="None", decimals=0)
    ss = Sheet("子会社見込み", [KIND, ORG], [YEAR, MONTH], [model("現地_%s_%s" % (n, v), **hide) for n in loc for v in ("実績", "前回", "今回")] + [forecast(n, "現地_%s_実績" % n, "現地_%s_%s" % (n, sv), till=NOV, **l0) for n in loc] + [calc("利益", "{売上} - {直接費} - {共通費}", **l0), model("換算レート（期中平均）", "換算レート（円）", decimals=4), model("金額の単位", **hide),
        calc("売上（百万円）", "{売上} * {換算レート（期中平均）} * {金額の単位} / 1000000", rows="Sum", decimals=1), calc("利益（百万円）", "{利益} * {換算レート（期中平均）} * {金額の単位} / 1000000", rows="Sum", decimals=1)],
        [FY27, kind("子会社")], "売上、直接費、共通費は現地通貨（MYRとTHBは千、IDRとVNDは百万）で入力します。期中平均レートで円に換算します。", in_rows=True, label=170)
    fx = Sheet("換算レート", [("換算レート", "通貨"), ("換算レート", "種類")], [YEAR, MONTH], [model("レート（円）", width=70)], [FY27], "1通貨あたりの円。通貨、月、種類（期中平均、月末、予算）ごとに1つです。", decimals=4)
    group = Sheet("全社の着地見込み", [KIND, ORG], [YEAR, MONTH], [model("利益の予算", "予算", **hide), model("利益の前回の見込み", "前回", **hide), model("利益の実績（締めに使う）", "実績", **hide), link("拠点の利益", "月次見込み", "利益"), link("間接費用", "間接部門見込み", "見込み"), link("直接費用", "直接部門見込み", "見込み"), link("子会社の利益", "子会社見込み", "利益（百万円）"),
        forecast("締め", "実績", "前回", **hide), calc("見込み", "IF({締め}.CLOSEDPERIOD, {実績}, {拠点の利益} - {間接費用} - {直接費用} + {子会社の利益})", rows="Sum")] + year, [FY27], "単位：百万円。拠点と海外子会社は利益、間接部門と直接部門は費用をマイナスで集めています。", label=190, total_label="全社の営業利益")
    case = Sheet("関西支社の3つの案", [("案", "項目")], [("案", "案")], [model("案の値", "FY27の着地", width=130)], [], "金額の単位：百万円。案1は1〜3月の稼働率が5ポイント下がる場合、案2は案1に加えて1〜3月の中途採用14名を4月以降に延ばす場合です。", decimals=0, label=230)
    nx, m0 = lambda n: model("来年度_" + n, **hide), dict(rows="Sum", decimals=0)
    nb = Sheet("年次予算", [ORG], [], [nx(n) for n in ("単価", "1人あたり人件費", "外注の利益", "要員数_" + vn, "稼働率（％）_" + vn)] + ([nx("Final")] if vn != "1st" else []) + [model("来年度_今年度の着地", "今年度の着地", width=96), model("来年度_目標", "目標", width=76),
        calc("単価", "{来年度_単価}", rows="None", decimals=3, width=64), calc("1人あたり人件費", "{来年度_1人あたり人件費}", rows="None", decimals=3, width=116), number("要員数（平均）", "来年度_要員数_" + vn, width=126), number("稼働率（％）", "来年度_稼働率（％）_" + vn, rows="None", decimals=1, width=112),
        calc("売上", "ROUND({要員数（平均）} * {稼働率（％）} / 100 * {来年度_単価} * 12, 0)", **m0), calc("人件費", "ROUND({要員数（平均）} * {来年度_1人あたり人件費} * 12, 0)", **m0), calc("外注の利益−経費", "{来年度_外注の利益} - ROUND({売上} * 0.016, 0)", width=140, **m0),
        model("来年度_1st", "1st", width=76), calc("2nd", "{売上} - {人件費} + {外注の利益−経費}", width=76, **m0), number("Final", "2nd" if vn == "1st" else "来年度_Final", decimals=1, width=84), calc("目標との差", "ROUND({Final} - {目標}, 1) + 0", decimals=1, width=88), text_entry("計画の根拠", width=200)] + status(False),
        [kind("拠点")], "金額の単位：百万円。来年度（FY28）の前提は、単価2%増、昇給3%です（1人1か月分）。要員数と稼働率を入れると、2ndの利益を計算します。", decimals=0, label=110, width=76, total_label="合計")
    pred = Sheet("統計予測", [ORG], [YEAR, MONTH], [model("売上合計_実績", **hide), forecast("売上（統計の予測）", "売上合計_実績", "売上合計_前回", start="2024-04-01", till=DEC, width=130), model("売上合計_今回", "担当者の見込み", width=110)], [("日付", "年度", ["FY25", "FY26", "FY27"]), kind("拠点")], "単位：百万円。2024年4月〜2026年12月の33か月の実績から、2027年1〜3月の売上を予測します。", decimals=0, label=190, total_label="合計", open_years=YEARS[1:])
    return [hq, site, group, case, bu, ss, fx, pred, nb]


def main(model_id, name="計画シート", out=os.path.join(HERE, "plan"), state="s2", run="1", only=""):
    global STATE, RUN
    STATE, RUN = state, run; ss = [s for s in sheets(bool(only)) if not only or s.name in only.split(",")]
    if os.path.isdir(out): shutil.rmtree(out)
    files = plan(name, model_id, ss)
    for p, o in files.items(): q = os.path.join(out, *p.split("/")); os.makedirs(os.path.dirname(q), exist_ok=True); json.dump(o, open(q, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("state:", state, "files:", len(files), "sheets:", [s.name for s in ss], "%.0f KB" % (sum(len(json.dumps(o, ensure_ascii=False).encode()) for o in files.values()) / 1024))


if __name__ == "__main__": main(*sys.argv[1:])
