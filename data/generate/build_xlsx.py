# -*- coding: utf-8 -*-
"""Workbook that lets people look at the sample data (Yu Gothic UI, the look of the README, live formulas). The small pictures in icons/ are the official icons of docs/readme/icons on a white tile."""
import json, os
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as rc, xl_col_to_name as cn
import gen_data as g
from gen_data import M

OUT = os.path.join(g.HERE, "FabricPlanning_SampleData.xlsx")
S = json.load(open(os.path.join(g.HERE, "scene.json"), encoding="utf-8"))
B40, B60, B80, B150, B160, INK, SUB, LINE, GRAY = "#033F38", "#0A5C50", "#117865", "#C0ECDD", "#E3F7EF", "#242424", "#616161", "#CFE3DC", "#F3F6F5"
MINT, GOLD, LIME, SKY, HEADC = "#3BD9BC", "#FFC83D", "#A8E05F", "#58CCF7", "#08392F"   # planning, settled figures, people correct data, Ontology, band
ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
ALT = dict(fabric="Microsoft Fabricのアイコン", plan="計画シート（Plan）のアイコン", report="Power BIレポートのアイコン", lakehouse="レイクハウスのアイコン", ontology="Ontologyのアイコン")
ROLE = {"はじめに": ("fabric", MINT), "組織": ("lakehouse", SKY), "コスト明細": ("lakehouse", GOLD), "拠点の実績": ("lakehouse", GOLD), "換算レート": ("lakehouse", GOLD), "見込みと連結会計の照合": ("report", GOLD), "事業別PL・BU別PL": ("report", LIME), "KPI（FTE）": ("plan", LIME), "組織変更": ("ontology", SKY)}   # the others: plan, MINT
FONT = "Yu Gothic UI"
wb = xlsxwriter.Workbook(OUT, {"default_format_properties": {"font_name": FONT, "font_size": 10, "font_color": INK, "valign": "vcenter"}})
wb.set_properties({"title": "Workshop用サンプルデータ", "author": "", "comments": "すべて架空のデータです"})
_f = {}


def F(num=None, **k):
    key = (num, tuple(sorted(k.items())))
    if key not in _f:
        d = dict(font_name=FONT, font_scheme="none", font_size=10, font_color=INK, valign="vcenter"); d.update(k)
        if num: d["num_format"] = num
        _f[key] = wb.add_format(d)
    return _f[key]


BOR = dict(bottom=1, bottom_color=LINE)
HEAD = lambda **k: F(bold=True, font_color="#FFFFFF", bg_color=HEADC, text_wrap=True, border=1, border_color=HEADC, bottom=2, bottom_color=MINT, **k)
D1, D0, YEN, P1, D2 = "#,##0.0;[Color10]-#,##0.0;0.0".replace("[Color10]", ""), "#,##0;-#,##0;0", "#,##0", "0.0%", "0.00"
SG1, SG0 = "+#,##0.0;-#,##0.0;0.0", "+#,##0;-#,##0;0"
NAMES = []


def sheet(name, title, desc, widths, lines=1):
    """lines: lines of the description. More than one when it is wider than the table: what hangs over the right edge is cut off in print"""
    icon, color = ROLE.get(name, ("plan", MINT)); first = not NAMES; ws = wb.add_worksheet(name); ws.hide_gridlines(2); ws.set_tab_color(color); ws.set_landscape(); ws.set_paper(9); ws.fit_to_pages(1, 0); ws.set_margins(.4, .4, .5, .5); ws.set_footer("&C&\"%s\"&9&P / &N" % FONT)
    for i, w in enumerate(widths): ws.set_column(i, i, w)
    ws.set_row(0, 38 if first else 27, F(bg_color=HEADC)); ws.set_row(1, 18 * lines, F(bg_color=HEADC)); ws.set_row(2, 5, F(bg_color=color))
    ws.write(0, 0, title, F(bold=True, font_size=17 if first else 15, font_color="#FFFFFF", bg_color=HEADC, indent=6)); about = dict(font_color="#A9F2E2", bg_color=HEADC, indent=6)
    if lines == 1: ws.write(1, 0, desc, F(**about))
    else: ws.merge_range(1, 0, 1, len(widths) - 1, desc, F(text_wrap=True, **about))
    ws.insert_image(0, 0, os.path.join(ICONS, icon + ".png"), {"x_offset": 8, "y_offset": 14 if first else 8, "x_scale": .345, "y_scale": .345, "object_position": 2, "description": ALT[icon]})
    if first: ws.insert_image(0, 1, os.path.join(ICONS, "logos.png"), {"x_offset": 470, "y_offset": 8, "x_scale": .33, "y_scale": .33, "object_position": 2, "description": "MicrosoftとMicrosoft Fabricのロゴ"})
    NAMES.append(name); return ws


def table(ws, r0, head, rows, fmts, bold_rows=(), fills=None, height=None, first_bold=False, pad=True):
    """fmts: number format per column (None = text). A cell may be ("=formula", cached value)."""
    ws.set_row(r0, height or (30 if any("\n" in h for h in head) else 20))
    for j, h in enumerate(head): ws.write(r0, j, h, HEAD(align="center" if fmts[j] else "left"))
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            k = dict(BOR)
            if i in bold_rows: k.update(bold=True, bg_color=GRAY)
            elif fills and fills.get(j): k["bg_color"] = fills[j]
            if first_bold and j == 0: k["bold"] = True
            k.update(align="right", indent=1) if fmts[j] and pad else None
            f = F(fmts[j], **k)
            if isinstance(v, tuple): ws.write_formula(r0 + 1 + i, j, v[0], f, v[1])
            elif v is None or v == "": ws.write_blank(r0 + 1 + i, j, None, f)
            else: ws.write(r0 + 1 + i, j, v, f)
    return r0 + 1 + len(rows)


def chart(kind, title, w=620, h=260, sub=None, ytitle=None, ynum=None, ymin=None, legend="bottom"):
    c = wb.add_chart({"type": kind, **({"subtype": sub} if sub else {})}); ft = dict(name=FONT, size=9, color="#A9F2E2")
    c.set_title({"name": title, "name_font": dict(name=FONT, size=12, bold=True, color="#FFFFFF"), "overlay": False}); c.set_size({"width": w, "height": h}); c.set_chartarea({"border": {"none": True}, "gradient": {"colors": ["#021A16", HEADC, "#0F6656"], "angle": 45}}); c.set_plotarea({"fill": {"none": True}})
    c.set_x_axis({"num_font": ft, "line": {"color": "#A9F2E2"}, "major_tick_mark": "none"}); y = {"num_font": ft, "line": {"none": True}, "major_gridlines": {"visible": True, "line": {"color": "#2F6B5E", "width": .5}}}
    if ynum: y["num_format"] = ynum
    if ymin is not None: y["min"] = ymin
    c.set_y_axis(y); c.set_legend({"position": legend, "font": dict(name=FONT, size=9, color="#FFFFFF")} if legend else {"none": True}); return c


# ---------- 1 guide ----------
ws = sheet("はじめに", "Workshop用サンプルデータ", "Fabric Planning Workshopで使う、架空の会社のデータです。会社名、人名、金額は、すべて架空です。", [26, 104, 12, 16])
h2 = F(bold=True, font_size=12, font_color=HEADC); wrap = lambda **k: F(text_wrap=True, valign="top", **{**BOR, **k})


def block(r, title, head, rows, heights=None):
    ws.write(r, 0, title, h2); ws.set_row(r, 24); r += 1
    for j, h in enumerate(head): ws.write(r, j, h, HEAD())
    for i, x in enumerate(rows):
        r += 1; ws.set_row(r, (heights or {}).get(i, 18))
        for j, v in enumerate(x): ws.write(r, j, v, wrap(bold=j == 0, **({"num_format": YEN, "align": "right"} if j == 2 and isinstance(v, int) else {})))
    return r + 2


sz = S["size"]
r = block(3, "どんな会社か", ["項目", "設定"], [
    ["会社", "サンプル社（架空のコンサルティング会社）。国内5拠点と、海外子会社4社"],
    ["規模", "コンサルタント%s名、単体の売上 約%d億円、稼働率%.1f%%" % (format(sz["consultants"], ","), round(sz["sales_alone"] / 100, -1), sz["util"] * 100)],
    ["年度", "4月から翌年3月。FY27は2026年4月〜2027年3月"],
    ["間接部門（12部門）", "管理と支援の部門。採用、人材開発、社内IT、総務など"],
    ["直接部門（10部門）", "お客様を担当する、コンサルティングの部門。10のBU（事業の単位）"],
    ["期間", "コストの明細は2年度分（2025年4月〜2026年12月）、拠点の実績は33か月分"]])
r = block(r, "現実に近づけたところ", ["ところ", "内容"], [
    ["季節の動き", "稼働率は、新人が入る4月と、休みが多い5月、8月に下がり、年度末の3月に上がる"],
    ["費用の動き", "採用費は1月、4月、7月、10月に多い。研修費は4〜5月に集中する。賃料は毎月同じ"],
    ["部門をまたぐつながり", "拠点が中途採用を増やすと、採用部門の費用も増える（1人あたり310万円）"],
    ["よくある食い違い", "子会社の見込みと連結会計の数字に、4種類の差を入れた。賞与引当の見積もり、検収の時期、換算レートの種類、科目の違い"],
    ["呼び方の違い", "同じ年度を、SAPでは2026年度、社内ではFY27と呼ぶ"],
    ["数え方の違い", "FTEの数え方が、国によって違う。そのままでは、1人あたりの売上を比べられない"]])
guide_row = r

# ---------- 2 organisations ----------
ws2 = sheet("組織", "組織", "間接部門、直接部門、拠点、子会社を1つの表で管理します。金額の単位は百万円です。", [10, 28, 10, 10, 14, 10, 13])
bud = {c: S_["budget"] / M for c, S_ in g.hq.items()}
rows = [[x.org_id, x.org_name, x.org_type, x.unit_type, g.cc.get(x.org_id, ""), x.currency, bud.get(x.org_id)] for x in g.dim_org.itertuples()]
end = table(ws2, 3, ["コード", "名前", "区分", "単位", "原価センタ", "通貨", "FY27予算"], rows, [None, None, None, None, None, None, D0]); ws2.freeze_panes(4, 2); ws2.autofilter(3, 0, end - 1, 6)

# ---------- 3 cost lines ----------
ws3 = sheet("コスト明細", "コスト明細（SAPから取り出したファイルを想定）", "%s行。セッション4の部門別レポートと、セッション2の実績の元になります。自社で使うときは、列の並びを、使っているシステムの様式に合わせます。" % format(len(g.sap), ","), [11, 10, 10, 12, 13, 13, 24, 12, 20, 14, 16, 34])
cols = ["company_code", "sap_fiscal_year", "period", "posting_date", "document_no", "cost_center", "cost_center_name", "gl_account", "gl_account_name", "amount_jpy", "vendor", "text"]
head = ["会社コード", "会計年度", "会計期間", "転記日付", "伝票番号", "原価センタ", "原価センタ名", "勘定コード", "勘定科目名", "金額（円）", "取引先", "テキスト"]
for j, h in enumerate(head): ws3.write(3, j, h, HEAD(align="right" if j == 9 else "center" if j in (1, 2) else "left", indent=1 if j == 9 else 0))
tx, yn, ct = F(), F(YEN, align="right", indent=1), F(align="center")
for i, x in enumerate(g.sap[cols].itertuples(index=False), 4):
    for j, v in enumerate(x): ws3.write(i, j, int(v) if j in (1, 2, 9) else v, yn if j == 9 else ct if j in (1, 2) else tx)
ws3.freeze_panes(4, 0); ws3.autofilter(3, 0, 3 + len(g.sap), 11)

# ---------- 4 budget, actual and forecast of the support departments ----------
ws4 = sheet("間接部門予算・実績・見込み", "間接部門の予算、実績、見込み（FY27）", "単位：百万円。4〜11月は実績、12〜3月は入力前の見込み（薄い緑）。セッション2の画面の元になります。", [8, 24, 20, 9] + [7.5] * 12 + [11, 11])
ml = ["%d月" % (int(k[5:])) for k in g.FY27]; rows = []
R0 = 4
for c in [x[0] for x in g.HQ]:
    for a in sorted(g.BUD[c], key=lambda z: g.ORDER[z]):
        i = R0 + len(rows); v = [round(g.actual[c, a, k] / M, 3) for k in g.ACT_S2] + [round(int(x) / M, 1) for x in g.prev[c, a]]; b = round(int(g.budget[c, a].sum()) / M, 1)
        rows.append([c, g.name[c], a, b] + v + [("=SUM(E%d:P%d)" % (i + 1, i + 1), round(sum(v), 1)), ("=Q%d-D%d" % (i + 1, i + 1), round(sum(v) - b, 1))])
n = len(rows); tot = ["合計", "", ""] + [("=SUBTOTAL(9,%s%d:%s%d)" % (cn(j), R0 + 1, cn(j), R0 + n), round(sum(x[j][1] if isinstance(x[j], tuple) else x[j] for x in rows), 1)) for j in range(3, 18)]
end = table(ws4, 3, ["コード", "部門", "科目", "予算"] + ml + ["年度見込み", "予算との差"], rows + [tot], [None, None, None] + [D1] * 14 + [SG1], bold_rows=(n,), fills={j: B160 for j in range(12, 16)}, pad=False); ws4.freeze_panes(4, 3); ws4.autofilter(3, 0, 3 + n, 17)
hr = 3 + 1 + [i for i, x in enumerate(rows) if x[0] == "HQ05" and x[2] == "採用費"][0]; tr = 3 + 1 + [i for i, x in enumerate(rows) if x[0] == "HQ06" and x[2] == "研修費"][0]
c = chart("column", "採用費と研修費の月ごとの動き（百万円）", 760, 280)
for rr, nm_, col in ((hr, "採用費（採用）", MINT), (tr, "研修費（人材開発）", SKY)): c.add_series({"name": nm_, "categories": ["間接部門予算・実績・見込み", 3, 4, 3, 15], "values": ["間接部門予算・実績・見込み", rr, 4, rr, 15], "fill": {"color": col}, "gap": 60})
ws4.insert_chart(3, 19, c)

# ---------- 5 input card ----------
ws5 = sheet("入力カード（間接部門）", "入力カード（セッション2で間接部門の担当者が入力する内容）", "単位：百万円。12月初めの時点で、12月から3月の見込みを直します。", [22, 20, 11, 11, 11, 11, 60])
rows = []
for i, x in enumerate(g.card_hq.itertuples()): rows.append([x.org_name, x.account_name, "%s年%d月" % (x.month[:4], int(x.month[5:])), x.previous_forecast / M, x.new_forecast / M, ("=E%d-D%d" % (i + 5, i + 5), round(x.change / M, 1)), x.reason])
k = len(rows); rows.append(["合計", "", "", "", "", ("=SUM(F5:F%d)" % (k + 4), 41.0), ""])
end = table(ws5, 3, ["部門", "科目", "月", "入力前", "入力後", "差", "理由"], rows, [None, None, None, D1, D1, SG1, None], bold_rows=(k,), fills={4: B160, 6: B160}); ws5.freeze_panes(4, 0)
ws5b = sheet("経営管理の一覧", "経営管理の一覧（提出の状況と、入力による変化）", "単位：百万円。総務・ファシリティは、始めに修繕費を%d増やして提出し、経営管理が差し戻します。固定資産に計上する分を除いて%dに直すと、合計の増加は61から41になります。「提出状況」が空欄の部門は、まだ提出していません。" % tuple(S["first_try"]), [26, 12, 14, 12, 14, 14, 14], lines=2)
rows = [[x[1], x[6], x[7], x[2], x[3], x[4], ("=F%d-E%d" % (5 + i, 5 + i), x[5])] for i, x in enumerate(S["mgmt_list"])]; q = len(rows)
rows.append(["合計", "", ""] + [("=SUM(%s5:%s%d)" % (cn(j), cn(j), 4 + q), round(sum(x[i] for x in S["mgmt_list"]), 1)) for j, i in ((3, 2), (4, 3), (5, 4), (6, 5))])
table(ws5b, 3, ["部門", "提出状況", "確認状況", "予算", "入力前の\n見込み", "入力後の\n見込み", "入力による\n差"], rows, [None, None, None, D1, D1, D1, SG1], bold_rows=(q,), first_bold=True)

# ---------- 6 sites: actual ----------
ws6 = sheet("拠点の実績", "拠点の実績（33か月）", "金額の単位は百万円。セッション3の統計による予測と、着地見込みの元になります。", [10, 14, 9, 10, 9, 15, 11, 11, 11, 13, 11])
rows = [[x.month, x.org_name, int(x.headcount), int(x.experienced_hires), float(x.utilization), x.own_revenue / M, x.partner_revenue / M, x.labor_cost / M, x.partner_cost / M, x.project_expense / M, ("=F{0}+G{0}-H{0}-I{0}-J{0}".format(i + 5), x.site_profit / M)] for i, x in enumerate(g.site.sort_values(["org_id", "month"]).itertuples())]
end = table(ws6, 3, ["月", "拠点", "要員数", "中途採用", "稼働率", "売上\n（自社の要員）", "売上\n（外注）", "人件費", "外注費", "プロジェクト\n経費", "利益"], rows, [None, None, D0, D0, P1, D0, D0, D0, D0, D0, D0]); ws6.freeze_panes(4, 2); ws6.autofilter(3, 0, end - 1, 10)
c = chart("line", "稼働率の季節の動き", 760, 300, ynum="0%", ymin=.68)
for a_, (nm_, col, wd) in enumerate((("東京本社", MINT, 2.5), ("関西支社", GOLD, 2.0), ("北海道支社", SKY, 1.5))):
    s_ = 4 + [i for i, x in enumerate(rows) if x[1] == nm_][0]; c.add_series({"name": nm_, "categories": ["拠点の実績", s_, 0, s_ + 32, 0], "values": ["拠点の実績", s_, 4, s_ + 32, 4], "line": {"color": col, "width": wd}})
ws6.insert_chart(3, 12, c)

# ---------- 7 sites: plan ----------
ws7 = sheet("拠点の見込みと案", "拠点の予算、見込み、案", "売上＝要員数×稼働率×単価、人件費＝要員数×1人あたり人件費。百万円未満は四捨五入。セッション3の画面と同じ計算です。", [14, 8, 10, 9, 10, 9, 9, 11, 15, 10, 10, 10, 13, 10])
pr = g.site_plan.assign(o=g.site_plan.version.map({"予算": 0, "前回": 1, "今回": 2, "案1": 3, "案2": 4})).sort_values(["o", "org_id", "month"]); rows = []
for i, x in enumerate(pr.itertuples(), 5):
    rows.append([x.org_name, x.version, x.month, int(x.headcount), int(x.experienced_hires), float(x.utilization), float(x.price_mil), float(x.labor_per_head_mil), ("=ROUND(D{0}*F{0}*G{0},0)".format(i), x.own_revenue / M), ("=ROUND(D{0}*H{0},0)".format(i), x.labor_cost / M), x.partner_revenue / M, x.partner_cost / M,
                 ("=ROUND(I{0}*0.016,0)".format(i), x.project_expense / M), ("=I{0}+K{0}-J{0}-L{0}-M{0}".format(i), x.site_profit / M)])
end = table(ws7, 3, ["拠点", "版", "月", "要員数", "中途採用", "稼働率", "単価", "1人あたり\n人件費", "売上\n（自社の要員）", "人件費", "売上\n（外注）", "外注費", "プロジェクト\n経費", "利益"], rows, [None, None, None, D0, D0, P1, D2, "0.000", D0, D0, D0, D0, D0, D0], fills={3: B160, 4: B160, 5: B160, 6: B160}); ws7.freeze_panes(4, 3); ws7.autofilter(3, 0, end - 1, 13)

# ---------- 8 subsidiaries: plan in local currency ----------
ws7b = sheet("子会社の見込み", "海外子会社の実績、予算、見込み（FY27）", "現地通貨の金額を、円に換算します。今回の12月の売上は、セッション2の海外子会社の画面で入力する金額です。4〜11月の実績は、連結会計の数字の合計です。", [16, 8, 10, 11, 12, 12, 12, 12, 11, 12, 12])
UN = {"MYR": "千MYR", "THB": "千THB", "IDR": "百万IDR", "VND": "百万VND"}; rows = []
act = g.act_pl[g.act_pl.month.isin(g.ACT_S2)].assign(k=lambda x: x.account_id.str[:2].map({"S0": "s", "S1": "d", "S3": "c"})).groupby(["org_id", "month", "k"]).amount_local.sum().unstack()
for s_, sn, cur, *_ in g.SUB:
    q = [["実績", m_, int(x.s), int(x.d), int(x.c), g.FX[cur, m_][0]] for m_, x in act.loc[s_].iterrows()] + [[x.version, x.month, int(x.sales_local), int(x.direct_cost_local), int(x.common_cost_local), float(x.rate_jpy)] for x in g.sub_plan[g.sub_plan.org_id == s_].itertuples()]
    for ver, m_, a_, b_, c_, rt in q:
        i, un = 5 + len(rows), g.UNIT[s_]; op = a_ - b_ - c_
        rows.append([sn, ver, m_, UN[cur], a_, b_, c_, ("=E{0}-F{0}-G{0}".format(i), op), rt, ("=E{0}*{1}*I{0}/1000000".format(i, un), a_ * un * rt / M), ("=H{0}*{1}*I{0}/1000000".format(i, un), op * un * rt / M)])
end7b = table(ws7b, 3, ["子会社", "版", "月", "単位", "売上", "直接費", "共通費", "営業利益", "換算レート", "売上\n（百万円）", "営業利益\n（百万円）"], rows, [None, None, None, None, YEN, YEN, YEN, YEN, "General", D1, D1]); ws7b.freeze_panes(4, 3); ws7b.autofilter(3, 0, end7b - 1, 10); subrows = rows

# ---------- 9 company landing ----------
ws8 = sheet("全社の着地見込み", "全社の着地見込み（FY27）", "単位：百万円。入力や締めのたびに、どう変わるかを並べています。数字は、ほかのシートから数式で集めています。内部取引の消去は省いています。", [32, 13, 13, 13, 13, 13, 13, 13])
st = S["step"]; ks = ["予算", "前回", "間接部門の入力", "12月の締め", "拠点の入力", "案1", "案2"]; lab = [("拠点の利益", "site"), ("間接部門のコスト", "hq"), ("直接部門のコスト", "bu"), ("単体の営業利益", "alone"), ("海外子会社の営業利益", "sub"), ("全社の営業利益", "total")]
KT, KH = 13, 17  # Excel rows: heading of the Kansai table, its hires row
CT = KT + 1 + 10 + 4; ce = CT + len(g.BU) + 1  # heading and total row of the table of the client departments
rng = lambda sh, c_, last: "'%s'!$%s$5:$%s$%d" % (sh, c_, c_, last)
sa, sp_, sb_, poS, cl = "拠点の実績", "拠点の見込みと案", "子会社の見込み", "間接部門予算・実績・見込み", "コスト明細"; na, np_, ns, nl = 4 + len(g.site), 4 + len(g.site_plan), 4 + len(subrows), 4 + len(g.sap)
act_to = lambda m_: '=SUMPRODUCT((%s>="2026-04")*(%s<="%s")*%s)' % (rng(sa, "A", na), rng(sa, "A", na), m_, rng(sa, "K", na)); ver = lambda v, s_="": 'SUMIFS(%s,%s,"%s"%s)' % (rng(sp_, "N", np_), rng(sp_, "B", np_), v, ',%s,"%s"' % (rng(sp_, "A", np_), s_) if s_ else "")
sbv = lambda v: 'SUMIFS(%s,%s,"%s")' % (rng(sb_, "K", ns), rng(sb_, "B", ns), v); hq_ = lambda c_: "SUM(%s)" % rng(poS, c_, 4 + n)
dec_hq = '(%s=2026)*(%s=9)*(LEFT(%s,5)="00001")*%s' % tuple(rng(cl, c_, nl) for c_ in "BCFJ")
SRC = {"site": ["=" + ver("予算"), act_to("2026-11") + "+" + ver("前回"), "=C5", act_to("2026-12") + '+SUMPRODUCT((%s="前回")*(%s>="2027-01")*%s)' % tuple(rng(sp_, c_, np_) for c_ in "BCN"), act_to("2026-12") + "+" + ver("今回"), "=F5-%s+%s" % (ver("今回", "関西支社"), ver("案1")), "=F5-%s+%s" % (ver("今回", "関西支社"), ver("案2"))],
       "hq": ["=-" + hq_("D"), "=-" + hq_("Q"), "=C6-'入力カード（間接部門）'!$F$%d" % (5 + len(g.card_hq)), "=D6+%s-SUMPRODUCT(%s)/1000000" % (hq_("M"), dec_hq), "=E6", "=E6", "=E6+D%d" % (KT + 9)],
       "bu": ["=-B%d" % ce, "=-G%d" % ce, "=C7", "=-H%d" % ce, "=E7", "=E7", "=E7"], "sub": ["=" + sbv("予算"), "=%s+%s" % (sbv("実績"), sbv("前回")), "=C9", "=%s+%s" % (sbv("実績"), sbv("今回")), "=E9", "=E9", "=E9"]}
rows = []
for i, (n_, k_) in enumerate(lab):
    rows.append([n_] + [("=SUM(%s5:%s7)" % (cn(j), cn(j)), st[x][k_]) if k_ == "alone" else ("=%s8+%s9" % (cn(j), cn(j)), st[x][k_]) if k_ == "total" else (SRC[k_][j - 1], st[x][k_]) for j, x in enumerate(ks, 1)])
end = table(ws8, 3, ["", "予算", "前回の\n見込み", "間接部門の\n入力後", "12月の\n締め後", "拠点の\n入力後", "案1を\n反映", "案2を\n反映"], rows, [None] + [D0] * 7, bold_rows=(3, 5), first_bold=True)
ws8.write(end + 1, 0, "関西支社の3つの案（FY27の着地）", h2); k0 = end + 2; kk = S["kansai"]; vs = ["今回", "案1", "案2"]; pc = lambda v: "%.1f%%" % (v * 100)
u = lambda f: [f(kk[v]) for v in vs]; e0 = k0 + 1
rows = [["稼働率　%s月" % m_] + u(lambda x, z=z_: x["util"][z]) for z_, m_ in enumerate("123")] + [["1〜3月に入社する中途採用（人）"] + u(lambda x: sum(x["hires"])), ["売上"] + u(lambda x: x["sales"]), ["人件費"] + u(lambda x: x["labor"]), ["外注費、経費"] + u(lambda x: x["other"]),
        ["拠点の利益"] + [("=%s%d-%s%d-%s%d" % (cn(j), e0 + 5, cn(j), e0 + 6, cn(j), e0 + 7), kk[v]["profit"]) for j, v in enumerate(vs, 1)], ["今年度に減る採用費（採用部門）", 0, 0, ("=ROUND((B%d-D%d)*%s,0)" % (e0 + 4, e0 + 4, S["hire_fee"]), S["fee_moved"])], ["全社の営業利益（今年度）", ("=F10", st["拠点の入力"]["total"]), ("=G10", st["案1"]["total"]), ("=H10", st["案2"]["total"])], ["来年度に移る採用費", 0, 0, ("=D%d" % (e0 + 9), S["fee_moved"])]]
for j, h in enumerate(["", "基準案", "案1\n稼働率が\n5ポイント\n下がる", "案2\n案1に加え、\n採用を4月\n以降に延ばす"]): ws8.write(k0, j, h, HEAD(align="left" if not j else "center"))
ws8.set_row(k0, 62)
for i, x in enumerate(rows):
    for j, v in enumerate(x):
        f = F(None if not j else P1 if i < 3 else D0, align="right" if j else "left", indent=1 if j else 0, **{**BOR, **({"bold": True, "bg_color": GRAY} if i in (7, 9) else {"bold": True} if j == 0 else {})})
        ws8.write_formula(k0 + 1 + i, j, v[0], f, v[1]) if isinstance(v, tuple) else ws8.write(k0 + 1 + i, j, v, f)
ws8.write(k0 + len(rows) + 1, 0, "案2は、今年度だけを見ると案1より全社の利益が%d増えます。ただし、採用費%dは来年度に移るだけです。拠点の利益は、案1より%d減ります。" % (st["案2"]["total"] - st["案1"]["total"], S["fee_moved"], kk["案1"]["profit"] - kk["案2"]["profit"]), F(font_color=SUB))
assert (k0 + 1, e0 + 4, k0 + 1 + 9) == (KT, KH, KT + 9), (k0, e0)
ws8.write(CT - 2, 0, "直接部門のコストの内訳", h2); rows = []
for i, (c_, n_, *_) in enumerate(g.BU, CT + 1):
    a8_ = sum(g.actual[c_, a, k] for a in g.BUD[c_] for k in g.ACT_S2) / M; f4_ = [sum(int(g.prev[c_, a][j]) for a in g.BUD[c_]) / M for j in range(4)]; d_ = sum(g.actual[c_, a, g.DEC] for a in g.BUD[c_]) / M; r13 = sum(f4_[1:])
    rows.append([n_, g.hq[c_]["budget"] / M, round(a8_, 3), round(f4_[0], 1), round(r13, 1), round(d_, 3), ("=C{0}+D{0}+E{0}".format(i), a8_ + f4_[0] + r13), ("=C{0}+F{0}+E{0}".format(i), a8_ + d_ + r13)])
rows.append(["合計"] + [("=SUM(%s%d:%s%d)" % (cn(j), CT + 1, cn(j), ce - 1), sum(x[j][1] if isinstance(x[j], tuple) else x[j] for x in rows)) for j in range(1, 8)])
table(ws8, CT - 1, ["", "予算", "4〜11月の\n実績", "12月の\n見込み", "1〜3月の\n見込み", "12月の\n実績", "前回の\n見込み", "12月の\n締め後"], rows, [None] + [D1] * 7, bold_rows=(len(rows) - 1,), first_bold=True)
c = chart("column", "全社の営業利益の見込み（百万円）", 560, 300, ymin=5400, ynum="#,##0", legend=None)
c.add_series({"name": "全社の営業利益", "categories": ["全社の着地見込み", 3, 1, 3, 7], "values": ["全社の着地見込み", 9, 1, 9, 7], "fill": {"color": MINT}, "gap": 55, "data_labels": {"value": True, "font": dict(name=FONT, size=10, bold=True, color="#FFFFFF"), "num_format": "#,##0"}, "points": [{"fill": {"color": "#C9D8D4"}}] + [{"fill": {"color": MINT}}] * 4 + [{"fill": {"color": GOLD}}] * 2})
ws8.insert_chart(3, 9, c)

# ---------- next year's budget ----------
ws8c = sheet("来年度の予算（拠点）", "来年度（FY28）の拠点の予算", "単位：百万円。セッション3の「年次予算」の元になります。計算のしかたは、「拠点の見込みと案」と同じです（12か月分）。", [16, 13, 13, 12, 12, 12, 13, 15, 12, 12, 13, 12, 12])
nb = g.next_site.assign(o=g.next_site.version.map({"今年度の着地": 0, "1st": 1, "2nd": 2, "Final": 3})).sort_values(["o", "org_id"]); sites = list(dict.fromkeys(nb.org_name)); VS = ["今年度の着地", "1st", "2nd", "Final"]
D8 = 3 + 1 + len(sites) + 1 + 2; first, last = D8 + 2, D8 + 1 + len(nb); val = {(x.org_name, x.version): x.site_profit_mil for x in nb.itertuples()}; tg = {x.org_name: x.target_profit_mil for x in nb.itertuples()}
sf = lambda i, v: ('=SUMIFS($M$%d:$M$%d,$A$%d:$A$%d,$A%d,$C$%d:$C$%d,"%s")' % (first, last, first, last, i, first, last, v))
rows = [[s_, (sf(i, VS[0]), val[s_, VS[0]]), tg[s_], (sf(i, "1st"), val[s_, "1st"]), (sf(i, "2nd"), val[s_, "2nd"]), (sf(i, "Final"), val[s_, "Final"]), ("=F%d-C%d" % (i, i), val[s_, "Final"] - tg[s_])] for i, s_ in enumerate(sites, 5)]; e_ = 4 + len(sites)
rows.append(["合計"] + [("=SUM(%s5:%s%d)" % (cn(j), cn(j), e_), sum(x[j][1] if isinstance(x[j], tuple) else x[j] for x in rows)) for j in range(1, 6)] + [("=F%d-C%d" % (e_ + 1, e_ + 1), 0)])
table(ws8c, 3, ["拠点の利益", "今年度の\n着地", "来年度の\n目標", "1st\nReview", "2nd\nReview", "Final\nReview", "目標との差\n（Final）"], rows, [None, D0, D0, D0, D0, D1, SG1], bold_rows=(len(sites),), first_bold=True)
ws8c.write(D8 - 1, 0, "計算の元（薄い緑は、セッション3で入力する欄）", h2); rows = []
for i, x in enumerate(nb.itertuples(), first):
    fy = x.version != VS[0]
    rows.append([x.org_name, x.fiscal_year, x.version, int(x.headcount), float(x.utilization), float(x.price_mil), float(x.labor_per_head_mil), ("=ROUND(D{0}*E{0}*F{0}*12,0)".format(i), x.own_revenue_mil) if fy else x.own_revenue_mil, ("=ROUND(D{0}*G{0}*12,0)".format(i), x.labor_cost_mil) if fy else x.labor_cost_mil, x.partner_profit_mil,
                 ("=ROUND(H{0}*0.016,0)".format(i), x.project_expense_mil) if fy else x.project_expense_mil, x.mgmt_adjustment_mil, ("=H{0}-I{0}+J{0}-K{0}+L{0}".format(i), x.site_profit_mil)])
table(ws8c, D8, ["拠点", "年度", "版", "要員数", "稼働率", "単価", "1人あたり\n人件費", "売上\n（自社の要員）", "人件費", "外注の利益", "プロジェクト\n経費", "経営管理の\n割り振り", "利益"], rows, [None, None, None, D0, P1, "0.000", "0.000", D0, D0, D0, D0, D1, D1])
ws8c.conditional_format(first - 1, 3, last - 1, 4, {"type": "formula", "criteria": '=$C%d="2nd"' % first, "format": wb.add_format({"bg_color": B160})})
ws8c.write(last + 1, 0, "今年度の着地は、4〜12月の実績と1〜3月の見込みの合計です（要員数と稼働率は平均）。Finalの計画は2ndと同じで、目標に足りない分を、経営管理が北海道支社を除く4拠点に割り振っています。", F(font_color=SUB))
ws8b = sheet("来年度の予算（間接部門）", "来年度（FY28）の間接部門の予算", "単位：百万円。セッション5の、組織変更の影響で使います。", [26, 14, 12, 12, 14, 14, 12])
rows = [[x.org_name, x.current_forecast_jpy / M, x.first_review_jpy / M, x.second_review_jpy / M, x.final_review_jpy / M, ("=E%d-B%d" % (i, i), (x.final_review_jpy - x.current_forecast_jpy) / M), ("=E%d/B%d-1" % (i, i), x.final_review_jpy / x.current_forecast_jpy - 1)] for i, x in enumerate(g.next_budget.itertuples(), 5)]; q = len(rows)
tt = [sum(x[j] for x in rows) for j in (1, 2, 3, 4)]; rows.append(["合計"] + [("=SUM(%s5:%s%d)" % (cn(j), cn(j), 4 + q), tt[j - 1]) for j in (1, 2, 3, 4)] + [("=E%d-B%d" % (5 + q, 5 + q), tt[3] - tt[0]), ("=E%d/B%d-1" % (5 + q, 5 + q), tt[3] / tt[0] - 1)])
table(ws8b, 3, ["部門", "今年度の\n見込み", "1st\nReview", "2nd\nReview", "Final Review\n（確定）", "今年度からの\n増減", "増減率"], rows, [None, D1, D0, D0, D0, SG1, "+0.0%;-0.0%;0.0%"], bold_rows=(q,), first_bold=True)

# ---------- reconciliation ----------
ws9 = sheet("見込みと連結会計の照合", "子会社の見込みと、連結会計の数字の照合（2026年12月）", "%d行のうち、100万円以上の差があるのは8行です（薄い緑）。差の理由は、セッション4で参加者が記録する内容です。" % S["recon_items"], [16, 26, 9, 13, 13, 13, 11, 11, 11, 11, 60])
U = {"MYR": "千MYR", "THB": "千THB", "IDR": "百万IDR", "VND": "百万VND"}; why = {(x[0], x[1]): x[5] for x in S["recon"]}; rows = []; hit = []
for i, x in enumerate(g.recon.itertuples(), 5):
    cur = g.CUR[x.org_id]; t = 1 if x.org_id == "SB03" else 0; un = g.UNIT[x.org_id]; re_, rr = g.FX[cur, g.DEC][t], g.FX[cur, g.DEC][0]
    rows.append([x.org_name, x.account_name, U[cur], x.estimate_local, x.registered_local, ("=D%d-E%d" % (i, i), x.diff_local), re_, ("=ROUND(D%d*%d*G%d/1000000,1)" % (i, un, i), x.estimate_mil_jpy), ("=ROUND(E%d*%d*%s/1000000,1)" % (i, un, repr(rr)), x.registered_mil_jpy), ("=ROUND(H%d-I%d,1)" % (i, i), x.diff_mil_jpy), why.get((x.org_name, x.account_name), "")])
end = table(ws9, 3, ["子会社", "科目", "単位", "見込み\n（現地通貨）", "連結会計\n（現地通貨）", "差\n（現地通貨）", "見込みの\n換算レート", "見込み\n（百万円）", "連結会計\n（百万円）", "差\n（百万円）", "差の理由"], rows, [None, None, None, YEN, YEN, SG0, "General", D1, D1, SG1, None])
ws9.conditional_format(4, 0, end - 1, 10, {"type": "formula", "criteria": "=ABS($J5)>=1", "format": wb.add_format({"bg_color": B150})}); ws9.freeze_panes(4, 2); ws9.autofilter(3, 0, end - 1, 10)

# ---------- 10 segment PL ----------
ws10 = sheet("事業別PL・BU別PL", "事業別PLと、BU別PL（2026年12月）", "単位：百万円。共通費を配賦率で分けます。薄い緑は、セッション4で経営管理が直す配賦率です。", [22, 20, 10, 10, 11, 14, 11, 11, 14, 11])
r = 3; ws10.set_row(r, 30)
for j, h in enumerate(["子会社", "事業、BU", "売上", "直接費", "配賦率\n（変更前）", "共通費の配賦\n（変更前）", "利益\n（変更前）", "配賦率\n（変更後）", "共通費の配賦\n（変更後）", "利益\n（変更後）"]): ws10.write(r, j, h, HEAD(align="center" if j > 1 else "left"))
r += 1
for s_, sn, *_ in g.SUB:
    a_, b_ = g.seg_pl(s_, 0), g.seg_pl(s_, 1); p = g.act_pl[(g.act_pl.org_id == s_) & (g.act_pl.month == g.DEC) & (g.act_pl.segment_id == "CM")]; cm = g.mil(s_, g.DEC, int(p.amount_local.sum())); top = r + 1
    for x, y in zip(a_, b_):
        for j, v in enumerate([sn, x["segment"], x["sales"], x["direct"], x["rate"], ("=ROUND($F$%d*E%d,1)" % (top + 3, r + 1), x["common"]), ("=C{0}-D{0}-F{0}".format(r + 1), round(x["sales"] - x["direct"] - x["common"], 1)), y["rate"], ("=ROUND($F$%d*H%d,1)" % (top + 3, r + 1), y["common"]), ("=C{0}-D{0}-I{0}".format(r + 1), round(x["sales"] - x["direct"] - y["common"], 1))]):
            f = F([None, None, D1, D1, "0%", D1, D1, "0%", D1, D1][j], **{**BOR, **({"bg_color": B160} if j == 7 else {}), **({"bold": True} if j == 0 else {})}); ws10.write_formula(r, j, v[0], f, v[1]) if isinstance(v, tuple) else ws10.write(r, j, v, f)
        r += 1
    # company totals use the amounts before rounding, so that they agree with the reconciliation sheet
    sm = lambda col, k_: ("=SUM(%s%d:%s%d)" % (col, top, col, top + 2), round(sum(k_), 1)); q = g.act_pl[(g.act_pl.org_id == s_) & (g.act_pl.month == g.DEC) & (g.act_pl.segment_id != "CM")]
    sale, direct = (round(g.mil(s_, g.DEC, int(q[m_].amount_local.sum())), 6) for m_ in (q.account_id < "S1", q.account_id > "S1")); op_ = round(sale - direct - round(cm, 6), 6)
    for j, v in enumerate([sn + "　合計", "", sale, direct, sm("E", [x["rate"] for x in a_]), round(cm, 6), ("=C{0}-D{0}-F{0}".format(r + 1), op_), sm("H", [x["rate"] for x in b_]), ("=F%d" % (r + 1), round(cm, 6)), ("=C{0}-D{0}-I{0}".format(r + 1), op_)]):
        f = F([None, None, D1, D1, "0%", D1, D1, "0%", D1, D1][j], bold=True, bg_color=GRAY, **BOR); ws10.write_formula(r, j, v[0], f, v[1]) if isinstance(v, tuple) else ws10.write(r, j, v, f) if v != "" else ws10.write_blank(r, j, None, f)
    r += 1
ws10.freeze_panes(4, 2); ws10.write(r + 1, 0, "会社の合計は、丸める前の金額で計算し、「見込みと連結会計の照合」と合わせています。四捨五入のため、3つを足した数字と0.1ずれることがあります。", F(font_color=SUB))

# ---------- 11 exchange rates ----------
ws11 = sheet("換算レート", "換算レート（1通貨あたりの円）", "架空の値です（2026年12月の相場に近い水準）。1〜3月は、12月と同じ値を使います。", [10, 12] + [10] * 12)
rows = [[c_, t_] + [float(x) for x in g.fx[(g.fx.currency == c_) & (g.fx.rate_type == t_)].sort_values("month").rate_jpy] for c_ in g.R12 for t_ in ("期中平均", "月末", "予算")]
table(ws11, 3, ["通貨", "種類"] + ["%s/%d" % (k[:4], int(k[5:])) for k in g.FY27], rows, [None, None] + ["0.00###"] * 12); ws11.freeze_panes(4, 2)

# ---------- 12 organisation changes ----------
ws12 = sheet("組織変更", "組織変更（2027年4月1日）", "セッション5で、統合したときに直すものを一覧で出します。", [18, 52, 38, 12, 14])
rows = [[x.change_type, x.old_org_name, x.new_org_name, float(x.ratio), x.effective_date] for x in g.org_change.itertuples()]
end = table(ws12, 3, ["種類", "今の組織", "新しい組織", "分ける割合", "有効になる日"], rows, [None, None, None, "0%", None], first_bold=True); mg = S["merge"]
ws12.write(end + 1, 0, "採用と人材開発を統合する場合に、直すもの", h2)
rows = [["来年度の予算", "2部門分（%s百万円と%s百万円）" % (format(mg["budget28"][0], ","), format(mg["budget28"][1], ",")), "経営管理が、新しい部門にまとめる"], ["実績と見込み", "2部門分（今年度の見込みは%s百万円と%s百万円）" % (format(mg["forecast"][0], ",.1f"), format(mg["forecast"][1], ",.1f")), "新旧の対応表で、集計し直す"],
        ["入力、承認する人", "%d名" % mg["people_in_out"], "経営管理が、割り当て直す"], ["帳票", "%d種類（%s）" % (len(mg["reports"]), "、".join(mg["reports"])), "対応表を直すと、部門の行が変わる"], ["見える範囲", "%d名" % mg["view"], "経営管理が、部門と利用者の対応を直す"]]
for j, h in enumerate(["直すもの", "対象", "直し方"]): ws12.write(end + 2, j, h, HEAD())
for i, x in enumerate(rows):
    ws12.set_row(end + 3 + i, 48 if i == 3 else 32 if i == 1 else 20)
    for j, v in enumerate(x): ws12.write(end + 3 + i, j, v, wrap(bold=j == 0))

# ---------- 13 KPI ----------
ws13 = sheet("KPI（FTE）", "子会社のKPI（FTE）と、1人あたりの売上（2026年12月）", "薄い緑は、セッション4で組5が直す欄です。値が変わるのは、マレーシア社とインドネシア社の2社です。同じ「FTE」でも、国によって数え方が違います。そろえると、インドネシア社の1人あたり売上は、ベトナム社を3割以上、上回ります。", [18, 13, 32, 13, 12, 17, 17, 70])
ky = {x[0]: x for x in S["kpi"]}; rows = [[x[0], x[1], x[2], x[3], x[4], ("=E%d/B%d" % (i, i), x[5]), ("=E%d/D%d" % (i, i), x[6]), ky[x[0]][5]] for i, x in enumerate(S["fte"], 5)]
assert all(ky[x[0]][2] == x[1] and ky[x[0]][4] == x[3] for x in S["fte"])
table(ws13, 3, ["子会社", "FTE\n報告の値", "今の数え方", "FTE\n調整した値", "売上\n（百万円）", "1人あたり売上\n（報告のまま）", "1人あたり売上\n（調整した後）", "直す理由"], rows, [None, D0, None, D0, D1, D2, D2, None], first_bold=True, height=32, fills={3: B160, 7: B160})

# ---------- back to the guide: list of sheets ----------
use = {"組織": ("32の組織。間接部門、直接部門、拠点、子会社", 32, "全体"), "コスト明細": ("部門、科目、取引先、金額。2年度分", len(g.sap), "2、4"), "間接部門予算・実績・見込み": ("12部門の科目別の数字", n, "2"), "入力カード（間接部門）": ("参加者が入力する数字と理由", len(g.card_hq), "2"),
       "経営管理の一覧": ("12部門の提出の状況と、入力による変化", 12, "2"), "拠点の実績": ("要員数、稼働率、売上、費用", len(g.site), "3"), "拠点の見込みと案": ("予算、前回と今回の見込み、2つの案", len(g.site_plan), "3"), "子会社の見込み": ("4社の現地通貨の実績、予算、見込み。円への換算", len(subrows), "2、3"), "全社の着地見込み": ("入力のたびに変わる着地と、3つの案の比較", "－", "3"), "来年度の予算（拠点）": ("拠点の利益の、目標、1st、2nd、Finalと、その計算の元", len(g.next_site), "3"), "来年度の予算（間接部門）": ("間接部門の、レビューごとの予算", 12, "5"), "見込みと連結会計の照合": ("4社の科目別の差と理由", len(g.recon), "2、4、5"),
       "事業別PL・BU別PL": ("配賦率を変える前と後", 12, "4"), "換算レート": ("5通貨。期中平均、月末、予算", 15, "2、4"), "組織変更": ("統合、分割、名称変更と、その影響", len(g.org_change), "5"), "KPI（FTE）": ("国ごとの数え方の違いと、調整した値、1人あたり売上", 4, "4、5")}
ws = wb.get_worksheet_by_name("はじめに"); r = guide_row; ws.write(r, 0, "シートの一覧", h2); ws.set_row(r, 24); r += 1
for j, h in enumerate(["シート", "内容", "行数", "使うセッション"]): ws.write(r, j, h, HEAD(align="right" if j == 2 else "left", indent=1 if j > 1 else 0))
for nme in NAMES[1:]:
    r += 1; t_ = use[nme]; ws.write_url(r, 0, "internal:'%s'!A1" % nme, F(font_color="#0C695A", underline=1, bold=True, **BOR), nme)
    ws.write(r, 1, t_[0], F(**BOR)); ws.write(r, 2, t_[1], F(YEN, align="right", indent=1, **BOR)); ws.write(r, 3, t_[2], F(align="left", indent=1, **BOR))
wb.close()
import re, shutil, zipfile
tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        b_ = zi.read(it.filename)
        if "theme" in it.filename: b_ = re.sub(r'(<a:(?:latin|ea|cs) typeface=")[^"]*(")', r"\g<1>" + FONT + r"\g<2>", re.sub(r'(<a:font script="[^"]*" typeface=")[^"]*(")', r"\g<1>" + FONT + r"\g<2>", b_.decode("utf-8"))).encode("utf-8")
        if "charts/chart" in it.filename: b_ = re.sub(r'<a:latin typeface="[^"]*"/>', '<a:latin typeface="%s"/><a:ea typeface="%s"/>' % (FONT, FONT), b_.decode("utf-8")).encode("utf-8")
        zo.writestr(it, b_)
shutil.move(tmp, OUT)
print("saved", OUT, os.path.getsize(OUT), NAMES)
