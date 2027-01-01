# -*- coding: utf-8 -*-
"""Write the definition of the Plan "変更の表" (five PowerTable sheets).

usage: python fabric/subsidiaries/build/plan_def.py        then: python fabric/subsidiaries/build/deploy.py plan
The format is that of sheets made on the screen (getDefinition). The id of the connection to the SQL database
is read from build/connection_id.txt when the item is created, so it is not kept in the repository.
"""
import json, os, shutil, sys, uuid

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "definitions", "変更の表.Plan")
SC = "https://developer.microsoft.com/json-schemas/fabric/item/plan/definition/%s/1.0.0/schema.json"
gid = lambda *n: str(uuid.uuid5(uuid.NAMESPACE_URL, "sample-workshop/plan/" + "/".join(n)))
TEXT, SELECT, DATE, NUMBER, CHECK, DECIMAL = 1, 2, 4, 6, 11, 13
GREEN = "#117865"
# The look of the tables. PowerTable needs the complete set of these settings: with only a few of them the sheet never finishes loading.
LOOK = {
    "globalStyles": {"chartScale": "individual", "columnHierarchyFontStyle": "normal", "columnHierarchyFontWeight": "normal", "columnStyle": None, "fontFamily": "Yu Gothic UI, Segoe UI, sans-serif", "fontSize": "13", "fontStyle": "normal", "fontWeight": "normal", "headerFontColor": "#242424", "headerFontSize": "13px", "headerFormat": True, "headerHeight": 34, "headerLabelOrient": "initial",
        "hierarchyFontStyle": "normal", "hierarchyfontWeight": "bold", "isFontFamilyChanged": True, "isHeaderIconVisible": False, "isHeightUpdatedManually": True, "rotateLabels": {"angle": 0, "enabled": False}, "rowHeight": 30, "showRowLabelEditor": False, "subTotalFontWeight": "semiBold", "textColor": "#242424", "varianceBarFont": 12},
    "gridStyles": {"autoWrapHeaderText": False, "bottomSpace": 0, "categoryGridLines": True, "categoryLabelColor": "#dddddd", "cellUpdateBackgroundColor": "#11786533", "chartSpacing": True, "columnSpacing": "off", "columnSpacingValue": 5, "compactSplitLine": True, "compactSplitLineColor": "#E0E0E0", "defaultColors": [GREEN] * 60, "direction": "ltr", "enableCategoryLabelColor": False,
        "fabricAccentColor": GREEN, "gridBackground": "#FFFFFF", "hatchStrokeColor": "#E3E3E3", "headerBackground": "#F5F5F5", "headerGridColor": "#BDBDBD", "headerGridLines": True, "headerSelectionBackgroundColor": "#FFFFFF", "horizontalMinorGridColor": "#EDEDED", "horizontalMinorGridLines": "solid", "iconColor": "#616161", "indentSpacing": 10, "isLevelIndent": False, "leftSpace": 0,
        "lineStyleColor": "#666666", "lineStyleFormat": "solid", "loaderColor": "#F5F5F5", "majorGridColor": "#FFFFFF", "majorGridLines": "off", "placeholderGridBackground": "#FFFFFF", "primaryColors": [GREEN] * 8, "restrictedCellBackgroundColor": "#e3e3e366", "rightSpace": 0, "rowDeleteBackgroundColor": "#d6455033", "rowDraggerLeftOffset": 0, "rowInsertBackgroundColor": "#3e9a3a33",
        "selectionBorderColor": GREEN, "showExpandCollapse": True, "showVAHighlight": True, "titleAndChartSpace": 4, "topSpace": 0, "verticalMinorGridColor": "#EDEDED", "verticalMinorGridLines": "solid"}}

# sheet: (table, [(column, database type, input type, name on the screen, width (0 = hidden), can be changed, extra settings)])
REASONS = ["賞与引当の見積もり違い", "検収の時期のずれ", "換算レートの種類の違い", "科目の違い", "その他"]
ONE = {"noOfDecimals": "1"}
LIST = {"selectionMethod": "LOAD_FROM_DATABASE", "options": [], "optionLinking": {"lookupConfig": [{"id": "account_id", "label": "account_name", "linkingColumn": "account_id", "order": 0, "schema": "dbo", "table": "account_list"}]}}
FIXED = {"selectionMethod": "MANUAL", "optionLinking": {}, "options": [{"backgroundColor": GREEN, "displayName": r, "fontColor": "#FFFFFF", "id": str(i), "order": i, "value": r} for i, r in enumerate(REASONS, 1)]}
MIL = "単位は百万円です"
SHEETS = {
    "差の理由": ("diff_reason", [("org_name", "nvarchar", TEXT, "子会社", 95, 0, {}), ("account_name", "nvarchar", TEXT, "科目", 162, 0, {}), ("estimate_mil", "decimal", DECIMAL, "見込み", 62, 0, {**ONE, "description": MIL}), ("registered_mil", "decimal", DECIMAL, "連結会計", 66, 0, {**ONE, "description": MIL}), ("diff_mil", "decimal", DECIMAL, "差", 50, 0, {**ONE, "description": MIL + "。見込みから連結会計を引いた金額です"}),
        ("reason", "nvarchar", TEXT, "理由", 352, 1, {"maximumAllowedLength": "400", "description": "差が出た理由を書きます"}), ("reason_type", "nvarchar", SELECT, "理由の種類", 176, 1, FIXED), ("reason_id", "nvarchar", TEXT, "番号", 0, 0, {"pk": True}), ("org_id", "nvarchar", TEXT, "会社コード", 0, 0, {}), ("month", "nvarchar", TEXT, "月", 0, 0, {}), ("account_id", "nvarchar", TEXT, "科目コード", 0, 0, {}), ("sort_no", "int", NUMBER, "並び順", 0, 0, {})]),
    "配賦率": ("sub_allocation", [("org_name", "nvarchar", TEXT, "子会社", 130, 0, {}), ("segment_name", "nvarchar", TEXT, "事業・BU", 180, 0, {}), ("allocation_pct", "decimal", DECIMAL, "配賦率", 110, 1, {**ONE, "min": "0", "max": "100", "suffix": "%", "allowNegative": False, "description": "共通費を分ける割合です。会社ごとに、合計を100%にします"}),
        ("allocation_id", "nvarchar", TEXT, "番号", 0, 0, {"pk": True}), ("org_id", "nvarchar", TEXT, "会社コード", 0, 0, {}), ("segment_id", "nvarchar", TEXT, "区分コード", 0, 0, {}), ("sort_no", "int", NUMBER, "並び順", 0, 0, {})]),
    "対応表": ("account_map", [("org_name", "nvarchar", TEXT, "子会社", 130, 0, {}), ("local_account", "nvarchar", TEXT, "コード", 80, 0, {}), ("local_account_name", "nvarchar", TEXT, "現地の科目名", 210, 0, {}), ("account_id", "nvarchar", SELECT, "共通の科目", 210, 1, {**LIST, "description": "空欄のマスで、共通の科目を選びます"}),
        ("map_id", "nvarchar", TEXT, "番号", 0, 0, {"pk": True}), ("org_id", "nvarchar", TEXT, "会社コード", 0, 0, {}), ("sort_no", "int", NUMBER, "並び順", 0, 0, {})]),
    "KPIの調整": ("kpi_adjust", [("org_name", "nvarchar", TEXT, "子会社", 110, 0, {}), ("kpi_name", "nvarchar", TEXT, "KPI", 56, 0, {}), ("reported_value", "decimal", DECIMAL, "報告の値", 78, 0, ONE), ("definition", "nvarchar", TEXT, "数え方", 206, 0, {"description": "各社が報告したときの数え方です"}),
        ("adjusted_value", "decimal", DECIMAL, "調整後の値", 92, 1, {**ONE, "min": "0", "max": "99999", "allowNegative": False, "description": "数え方をそろえた値です。FTEは、所定労働時間で換算し、外注の人を含めません"}), ("reason", "nvarchar", TEXT, "調整の理由", 470, 1, {"maximumAllowedLength": "400", "description": "値を直した理由を書きます"}),
        ("kpi_id", "nvarchar", TEXT, "番号", 0, 0, {"pk": True}), ("org_id", "nvarchar", TEXT, "会社コード", 0, 0, {}), ("month", "nvarchar", TEXT, "月", 0, 0, {}), ("sort_no", "int", NUMBER, "並び順", 0, 0, {})]),
    "部門の対応表": ("org_map", [("org_id", "nvarchar", TEXT, "元のコード", 95, 0, {}), ("org_name", "nvarchar", TEXT, "元の部門", 170, 0, {}), ("report_org_id", "nvarchar", TEXT, "集計するコード", 105, 1, {}), ("report_org_name", "nvarchar", TEXT, "集計する部門", 170, 1, {}), ("ratio_pct", "decimal", DECIMAL, "割合", 70, 1, {**ONE, "min": "0", "max": "100", "suffix": "%", "allowNegative": False}), ("valid_from", "date", DATE, "期間の始め", 110, 1, {}), ("valid_to", "date", DATE, "期間の終わり", 110, 0, {}), ("is_active", "bit", CHECK, "今使う行", 80, 0, {}),
        ("map_key", "int", NUMBER, "通し番号", 0, 0, {"pk": True, "identity": True}), ("source_id", "nvarchar", TEXT, "変わらない番号", 0, 0, {})]),
}
HIDDEN = {"部門の対応表"}                       # only for the facilitator; the planning team has no right to read this table
SORT = {"org_map": "source_id"}                 # the other sheets are sorted by sort_no
CAN_BE_EMPTY = {"reason", "reason_type", "account_id"}
HISTORY = {"businessKey": "source_id", "identifierKeys": {"activeFlag": "is_active", "allowEditStartDate": True, "effectiveDate": "", "startDate": "valid_from", "endDate": "valid_to", "endDateDefaultValue": "9999-12-31"}, "selectedColumns": ["report_org_id", "report_org_name", "ratio_pct"]}
NO_HISTORY = {"businessKey": "", "identifierKeys": {"activeFlag": "", "allowEditStartDate": False, "effectiveDate": "", "startDate": "", "endDate": "", "endDateDefaultValue": None}, "selectedColumns": []}


def column(table, source, c, db, kind, show, width, edit, x):
    x = dict(x); note, pk, auto = x.pop("description", ""), x.pop("pk", False), x.pop("identity", False); empty = table != "org_map" and c in CAN_BE_EMPTY and (c != "account_id" or table == "account_map")
    meta = {"dbMeta": {"isIdentity": auto, "isNullable": empty, "isPrimaryKey": pk, "type": db}, "isPrimaryKey": pk, "defaultValue": "", "defaultValueType": "NONE", "resetToDefaultOnRowModify": False, "updateValueOnRowModify": False}
    if kind == TEXT: meta.update(textFieldColumnType="Any Value", maximumAllowedLength="")
    if kind in (NUMBER, DECIMAL): meta.update(allowNegative=True, negativeValueFormat="-0", largeNumberAbbrevation="", thousandSeparator="", prefix="", suffix="", min="", max="")
    if kind == SELECT: meta.update(allowAddingNewOptions=False, isFilterBasedOnAnotherValue=False)
    if kind == DATE: meta.update(format="DEFAULT_LOCALE", min="", max="")   # any other text leaves the cells empty
    if kind == CHECK: meta.update(checkboxFormatType="Checkbox", checkedValue=1, unCheckedValue=0, defaultValue=0)
    return {"allowEdit": edit, "columnGuid": c, "columnMeta": {**meta, **x}, "columnName": c, "columnType": kind, "description": note, "displayName": show, "hideColumn": int(not width), "mandatory": int(not empty), "recordGuid": gid(table, c), "sourceId": source, "visualColumnType": 3 if kind == SELECT else 1}


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    def put(p, kind, o):
        f = os.path.join(OUT, p); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(json.dumps({"$schema": SC % kind, **o}, ensure_ascii=False, indent=2) + "\n")
    sheets = []
    for name, (table, cols) in SHEETS.items():
        s, v, src = gid(table), gid(table, "visual"), gid(table, "source"); b = "sheets/%s/visuals/%s/" % (s, v); past = table == "org_map"
        sheets.append({"displayName": name, "isHidden": name in HIDDEN, "recordGuid": s, "sheetType": "POWERTABLE", "workloadItemEntityVisuals": [{"isEmbedded": False, "visualId": v, "visualType": "POWERTABLE"}]})
        put(b + "source.json", "PowerTable/Source", {"source": {"connectionId": "{{connection_id}}", "creationMode": 2, "dbHost": "{{sql_host}}", "dbName": "{{sql_database}}", "fileImportType": None, "meta": {"connectionName": "sample_workshop_sql", "databaseId": "{{sqldb_id}}", "dbDisplayName": "sqldb_sample_workshop", "workspaceId": "{{workspace_id}}", "workspaceName": "〈ワークスペースの名前〉"},
            "recordGuid": src, "schemaName": "dbo", "sqlTargetArtifact": {"artifactId": "{{sqldb_id}}", "artifactType": "SQLDbNative", "workspaceId": "{{workspace_id}}"}, "tableName": table, "tableType": 1}})
        put(b + "columnConfigs.json", "PowerTable/ColumnConfigs", {"columnConfigs": [column(table, src, *c) for c in cols]})
        everyone = lambda what: [{"filter": {}, "filterType": 1, "name": "all_users", "recordGuid": gid(table, what, "rule")}]; one = lambda what, o, **k: {"name": what, "recordGuid": gid(table, what), "settings": o, "sourceId": src, **k}
        put(b + "sourceSettings.json", "PowerTable/Settings", {"sourceSettings": [one("SCD", {"config": HISTORY if past else NO_HISTORY, "enabled": past, "type": 2}), one("COMMENT_SETTINGS", {"displayComment": True, "notification": False, "rowLevelComments": False, "toggleAddonColumns": False}),
            one("ROW_ADD", {"enabled": past}, **({"filters": everyone("ROW_ADD")} if past else {})), one("ROW_UPDATE", {"enabled": True}, filters=everyone("ROW_UPDATE")), one("ROW_DELETE", {"enabled": False})]})
        state = {"columnMeta": {c[0]: {"width": c[4] or 100} for c in cols}, "manageMeasures": [{"id": c[0], "label": c[0], "measureType": "data", "name": c[0], "order": i, "visible": True} for i, c in enumerate(cols)], "sorting": [{"isCategory": True, "sortBy": SORT.get(table, "sort_no"), "sortType": 1}], **LOOK}
        put(b + "properties.json", "PowerTable/Properties", {"properties": {"properties": {"visualState": state, "visualType": 30}, "schema": "0.0.1"}})
    put("definition.json", "Definition", {"cube": {"partitionRefIds": []}, "sheets": sheets, "workloadItemName": "変更の表"})
    put("connectedPlanning/infobridge.json", "ConnectedPlanning/Infobridge", {"linkedQueries": [], "queryGroups": [], "sources": []})
    pane = lambda **k: {**{n: False for n in ("showFilterPane", "showDataPane", "showBookmarksPane", "showPersonalizePane", "showCommentsPane", "showVariablesPane", "showLumelAIPane")}, **k}
    put("planProperties.json", "PlanProperties", {"properties": {"dataStreamerConfig": {"enabled": False}, "workloadLevelFilterAssignments": [], "workloadLevelVariables": [], "workloadModeConfig": {"EDIT": pane(showFieldsPane=False, showElementsPane=False), "READ": pane()}}})
    print("sheets", {n: "%d columns" % len(c) for n, (_, c) in SHEETS.items()})


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")     # the Japanese names must not stop it when the output goes to a file or to another command
    main()
