# -*- coding: utf-8 -*-
"""Write the CSV files and scene.json (every figure the documents show)."""
import json, os, shutil
import pandas as pd
import gen_data as g
from gen_data import M

T = os.path.join(g.HERE, "tables"); R = os.path.join(g.HERE, "raw")
for d in (T, R):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
out = lambda df, n, d=T: df.to_csv(os.path.join(d, n + ".csv"), index=False, encoding="utf-8", lineterminator="\n")

# raw: what the source systems hand over (Japanese headings, one file per hand-over)
jp = {"company_code": "会社コード", "sap_fiscal_year": "会計年度", "period": "会計期間", "posting_date": "転記日付", "document_no": "伝票番号", "cost_center": "原価センタ", "cost_center_name": "原価センタ名", "gl_account": "勘定コード", "gl_account_name": "勘定科目名", "amount_jpy": "金額（円）", "vendor": "取引先", "text": "テキスト"}
raw = g.sap[list(jp)].rename(columns=jp); dec = g.sap.posting_date.str[:7] == g.DEC
out(raw[~dec], "sap_cost_lines_to_2026-11", R); out(raw[dec], "sap_cost_lines_2026-12", R)
for s, sn, cur, *_ in g.SUB: q = g.act_pl[(g.act_pl.org_id == s) & (g.act_pl.month == g.DEC)]; out(q.assign(currency=cur, unit=g.UNIT[s])[["org_id", "month", "account_id", "account_name", "segment_id", "currency", "unit", "amount_local"]], "ledger_pl_%s_2026-12" % s, R)
out(g.new_sub_pl, "new_company_pl_SB05_2026-12", R)

# tables: tidy tables for the lakehouse and the semantic models (English column names)
lines = g.sap.rename(columns={"gl_account": "account_id"})[["posting_date", "document_no", "org_id", "account_id", "amount_jpy", "vendor", "text"]]
bud = pd.DataFrame([[c, g.A[a], k, int(v)] for (c, a), b in g.budget.items() for k, v in zip(g.FY27, b)], columns=["org_id", "account_id", "month", "amount_jpy"])
fc = pd.DataFrame([[ver, c, g.A[a], k, int(v)] for ver, t in (("前回", g.prev), ("今回", g.new)) for (c, a), b in t.items() for k, v in zip(g.FC_S2, b)], columns=["version", "org_id", "account_id", "month", "amount_jpy"])
tabs = dict(dim_date=g.dim_date, dim_org=g.dim_org, dim_account=g.dim_account, dim_rank=g.dim_rank, dim_sub_account=g.dim_sub_account, dim_person=g.dim_person, dim_report=g.dim_report, fact_cost_lines=lines, fact_cost_budget=bud, fact_cost_forecast=fc, next_year_budget=g.next_budget,
            fact_site_actual=g.site, fact_site_rank_actual=g.site_rank, fact_site_plan=g.site_plan, fx_rate=g.fx, sub_pl=g.act_pl, sub_estimate=g.est, sub_plan=g.sub_plan, sub_allocation=g.alloc, sub_kpi=g.sub_kpi, diff_reason=g.diff_reason, new_company_account_map=g.new_sub_map,
            org_change=g.org_change, org_person=g.org_person, org_report=g.org_report, input_card_hq=g.card_hq, input_card_site=g.card_site, next_year_site=g.next_site, input_card_budget=g.card_budget, kpi_adjust=g.kpi_adjust)
for n, df in tabs.items(): out(df, n)

# scene.json
r1 = lambda v: round(v / M, 1); r0 = lambda v: int(round(v / M))
def screen_hq(c):
    grp = {}
    for a in g.BUD[c]:
        q = grp.setdefault(g.GRP[a], [0] * 7); act = sum(g.actual[c, a, k] for k in g.ACT_S2); m4 = [int(x) for x in g.new[c, a]]
        for i, v in enumerate([act] + m4 + [act + sum(m4), int(g.budget[c, a].sum())]): q[i] += v
    why = {a: w for d, a, _, w in g.CARD if d == c}; order = sorted(grp, key=lambda x: min(g.ORDER[a] for a in g.BUD[c] if g.GRP[a] == x))
    return [[n] + [r1(v) for v in grp[n]] + [r1(grp[n][5] - grp[n][6]), why.get(n, "")] for n in order]
ST = {"HQ01": ("提出", "承認"), "HQ02": ("提出", "承認"), "HQ03": ("提出", "確認待ち"), "HQ04": ("提出", "承認"), "HQ05": ("提出", "承認"), "HQ06": ("提出", "確認待ち"), "HQ07": ("提出", "確認待ち"), "HQ08": ("提出", "確認待ち"),
      "HQ09": ("提出", "承認"), "HQ10": ("差し戻し", "差し戻し"), "HQ11": ("提出", "確認待ち"), "HQ12": ("", "")}
extra = {"HQ10": int((g.FIRST_TRY - 15.0) * M)}
mgmt = [[c, n, r1(g.hq[c]["budget"]), r1(g.hq[c]["prev"]), r1(g.hq[c]["new"] + extra.get(c, 0)), r1(g.hq[c]["new"] + extra.get(c, 0) - g.hq[c]["prev"]), *ST[c]] for c, n, *_ in g.HQ]
nine = g.site[(g.site.org_id == g.K) & g.site.month.isin(g.FY27[:9])]
def kansai(v):
    q = g.site_plan[(g.site_plan.org_id == g.K) & (g.site_plan.version == v) & g.site_plan.month.isin(g.FC_S3)]; f = lambda c: r0(int(nine[c].sum()) + int(q[c].sum()))
    return dict(util=[float(x) for x in q.utilization], heads=[int(x) for x in q.headcount], hires=[int(x) for x in q.experienced_hires], sales=f("own_revenue") + f("partner_revenue"), labor=f("labor_cost"), other=f("partner_cost") + f("project_expense"), profit=f("site_profit"))
kb = g.site_plan[(g.site_plan.org_id == g.K) & (g.site_plan.version == "予算")]
step = {k: dict(site=r0(v[0]), hq=r0(v[1]), bu=r0(v[2]), alone=r0(sum(v[:3])), sub=r0(v[3]), total=r0(sum(v))) for k, v in g.step.items()}
rec = g.recon[g.recon.diff_mil_jpy.abs() >= 1]; why = {(x.org_id, x.account_id): x for x in g.diff_reason.itertuples()}; per = g.dim_person.set_index("person_id")
def reason(s, a):
    x = why.get((s, a)) or why.get((s, "ALL")) or next(y for (z, _), y in why.items() if z == s); return [x.reason, x.reason_type, per.loc[x.person_id, "title"], x.recorded_at]
seg = [g.seg_pl("SB01", 0), g.seg_pl("SB01", 1)]
mg = ["HQ05", "HQ06"]; op, orp = g.org_person[g.org_person.org_id.isin(mg)], g.org_report[g.org_report.org_id.isin(mg)]
merge = dict(budget28=[g.fy28[c] for c in mg], forecast=[r1(g.hq[c]["land"]) for c in mg], people_in_out=int(op.role.isin(["入力", "承認"]).sum()), people=[[per.loc[x.person_id, "title"], x.role] for x in op.itertuples()],
             reports=g.dim_report[g.dim_report.report_id.isin(orp.report_id)].report_name.tolist(), view=int(op[op.role.isin(["入力", "承認"])].person_id.nunique()))
fx = {c: dict(avg=v[0], end=v[1], budget=v[2]) for c, v in g.R12.items()}
sub_in = [[g.name[s], cur, int(sum(v for (x, a), v in g.e.items() if x == s and a < "S1")), g.UNIT[s], fx[cur]["avg"], round(g.mil(s, g.DEC, sum(v for (x, a), v in g.e.items() if x == s and a < "S1")), 1)] for s, _, cur, *_ in g.SUB]
site_chg = [[g.name[s], g.WHY_SITE[s], r0(g.pf_("前回", g.FC_S3, s)), r0(g.pf_("今回", g.FC_S3, s))] for s in g.SP]
t9 = g.site[g.site.month.isin(g.FY27[:9])]
ns = {(x.org_id, x.version): x for x in g.next_site.itertuples()}; tot = lambda v: round(sum(ns[s, v].site_profit_mil for s in g.SP), 1)
budget28 = dict(price_up=g.NB_PRICE, pay_up=g.NB_PAY, locked=g.name[g.NB_LOCK], landing=int(tot("今年度の着地")), target=g.NB_TARGET, first=int(tot("1st")), second=int(tot("2nd")), final=round(tot("Final")),
                sites=[dict(name=g.name[s], landing=int(ns[s, "今年度の着地"].site_profit_mil), target=int(ns[s, "1st"].target_profit_mil), first=int(ns[s, "1st"].site_profit_mil), second=int(ns[s, "2nd"].site_profit_mil), adjust=float(ns[s, "Final"].mgmt_adjustment_mil), final=float(ns[s, "Final"].site_profit_mil),
                            heads=[int(ns[s, "1st"].headcount), int(ns[s, "2nd"].headcount)], util=[float(ns[s, "1st"].utilization), float(ns[s, "2nd"].utilization)], sales=int(ns[s, "2nd"].own_revenue_mil), labor=int(ns[s, "2nd"].labor_cost_mil), reason=g.WHY_NB[s]) for s in g.SP])
kq = g.sub_kpi.set_index("org_id"); kpi = [[x.org_name, x.kpi_name, x.reported_value, x.definition, x.adjusted_value_answer, x.reason_answer, float(kq.loc[x.org_id, "sales_per_fte_reported"]), float(kq.loc[x.org_id, "sales_per_fte_standard"])] for x in g.kpi_adjust.itertuples()]
scene = dict(hq_screen={c: screen_hq(c) for c in ("HQ05", "HQ06", "HQ08", "HQ10", "HQ11")}, mgmt_list=mgmt, mgmt_after=[r1(g.G("prev", g.HQ)), r1(g.G("new", g.HQ)), r1(g.G("budget", g.HQ))], first_try=[g.FIRST_TRY, 15.0], sub_input=sub_in, step=step, site_change=site_chg,
             kansai={v: kansai(v) for v in ("今回", "案1", "案2")}, kansai_budget_profit=r0(int(kb.site_profit.sum())), hire_fee=g.FEE, hires_moved=sum(g.HIRE1[g.K]), fee_moved=r0(g.fee_r),
             recon=[[x.org_name, x.account_name, x.estimate_mil_jpy, x.registered_mil_jpy, x.diff_mil_jpy, *reason(x.org_id, x.account_id)] for x in rec.itertuples()], recon_items=len(g.recon), seg=seg, merge=merge, budget28=budget28, kpi=kpi,
             fte=g.sub_kpi[["org_name", "fte_reported", "fte_definition", "fte_standard", "sales_mil_jpy", "sales_per_fte_reported", "sales_per_fte_standard"]].values.tolist(), fx=fx,
             size=dict(lines=len(g.sap), lines_dec=int(dec.sum()), site_rank=len(g.site_rank), consultants=int(g.site[g.site.month == g.DEC].headcount.sum()), months=len(g.months(2025, 2027)) - 3, util=round(float((t9.utilization * t9.headcount).sum() / t9.headcount.sum()), 3), labour=round(float(t9.labor_cost.sum() / t9.own_revenue.sum()), 3),
                       sales_alone=r0(int(t9.own_revenue.sum() + t9.partner_revenue.sum()) + int(g.site_plan[(g.site_plan.version == "今回")][["own_revenue", "partner_revenue"]].sum().sum())), rows={n: len(d) for n, d in tabs.items()}))
json.dump(scene, open(os.path.join(g.HERE, "scene.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({n: len(d) for n, d in tabs.items()}); print("raw", len(raw), int(dec.sum())); print(json.dumps({k: scene[k] for k in ("budget28", "kpi", "step", "kansai", "site_change", "merge", "seg", "sub_input", "size")}, ensure_ascii=False)[:5200])
