# -*- coding: utf-8 -*-
"""Independent check: reads only the CSV files and scene.json, never the generator."""
import glob, json, os, re, sys
import pandas as pd

sys.stdout.reconfigure(errors="replace")  # the Japanese labels must not stop the check when the output goes to a file or to another command

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = 1_000_000
D = {os.path.basename(f)[:-4]: pd.read_csv(f, dtype={"account_id": str, "local_account": str}) for f in glob.glob(os.path.join(H, "tables", "*.csv"))}; S = json.load(open(os.path.join(H, "scene.json"), encoding="utf-8")); n_ok = 0


def ok(label, cond, info=""):
    global n_ok
    print("OK " if cond else "NG ", label, info if not cond else ""); n_ok += bool(cond); assert cond, label


L = D["fact_cost_lines"].assign(month=lambda x: x.posting_date.str[:7]); B, F, O = D["fact_cost_budget"], D["fact_cost_forecast"], D["dim_org"].set_index("org_id")
a8 = [m for m in sorted(B.month.unique())[:8]]; f4 = sorted(B.month.unique())[8:]; dec, q4 = f4[0], f4[1:]
ok("cost lines: positive, unique document numbers", (L.amount_jpy > 0).all() and L.document_no.is_unique)
raw = pd.concat(pd.read_csv(f) for f in glob.glob(os.path.join(H, "raw", "sap_*.csv"))); ok("raw SAP files equal the tidy table", len(raw) == len(L) and raw["金額（円）"].sum() == L.amount_jpy.sum())
ok("SAP year and period follow the posting date", all(int(p[:4]) - (int(p[5:7]) < 4) == y and (int(p[5:7]) - 4) % 12 + 1 == k for p, y, k in zip(raw["転記日付"], raw["会計年度"], raw["会計期間"])))
wd = pd.to_datetime(L.posting_date); ok("weekend postings only for month-end entries", ((wd.dt.day_of_week < 5) | wd.dt.is_month_end).all()); ok("document numbers follow the posting date", L.sort_values("document_no").posting_date.is_monotonic_increasing)
ok("budget: every month positive", (B.amount_jpy > 0).all()); ok("forecast: every month positive", (F.amount_jpy > 0).all())
isg = lambda t: lambda ids: [O.loc[i, "org_type"] == t for i in ids]
def cost(kind, ver, with_dec):
    act = L[isg(kind)(L.org_id)]; fc = F[(F.version == ver)]; fc = fc[isg(kind)(fc.org_id)]
    return act[act.month.isin(a8 + ([dec] if with_dec else []))].amount_jpy.sum() + fc[fc.month.isin(q4 if with_dec else f4)].amount_jpy.sum()
st, sp = D["fact_site_actual"], D["fact_site_plan"]; rk = D["fact_site_rank_actual"]
ok("site actual: profit formula", ((st.own_revenue + st.partner_revenue - st.labor_cost - st.partner_cost - st.project_expense) == st.site_profit).all())
g = rk.assign(w=rk.headcount * rk.utilization).groupby(["month", "org_id"]).agg(h=("headcount", "sum"), r=("own_revenue", "sum"), l=("labor_cost", "sum"), w=("w", "sum")).reset_index().merge(st, on=["month", "org_id"])
ok("ranks add up to the site", (g.h == g.headcount).all() and (g.r == g.own_revenue).all() and (g.l == g.labor_cost).all() and ((g.w / g.h - g.utilization).abs() < 1e-3).all())
rnd = lambda v: (v / M).round() * M
ok("site plan: people x utilisation x price", (rnd(sp.headcount * sp.utilization * sp.price_mil * M) == sp.own_revenue).all() and (rnd(sp.headcount * sp.labor_per_head_mil * M) == sp.labor_cost).all())
ok("site plan: project expense is 1.6% of the rounded own revenue", (((sp.own_revenue / M * .016 + .5) // 1) * M == sp.project_expense).all())
ok("site plan: profit formula", ((sp.own_revenue + sp.partner_revenue - sp.labor_cost - sp.partner_cost - sp.project_expense) == sp.site_profit).all())
ok("33 months of history for the statistical forecast", (st.groupby("org_id").month.nunique() == 33).all())
pf = lambda v, ms, s=None: sp[(sp.version == v) & sp.month.isin(ms) & (sp.org_id == s if s else True)].site_profit.sum(); s8, sd = st[st.month.isin(a8)].site_profit.sum(), st[st.month == dec].site_profit.sum(); K = "ST02"
P = D["sub_pl"].merge(D["dim_sub_account"][["account_id", "sign"]], on="account_id"); fx = D["fx_rate"]; ok("one rate per currency, month and type", not fx.duplicated(["currency", "month", "rate_type"]).any())
rate = fx.set_index(["currency", "month", "rate_type"]).rate_jpy; unit = {"MYR": 1000, "THB": 1000, "IDR": 1_000_000, "VND": 1_000_000}; P["jpy"] = [v * unit[O.loc[o, "currency"]] * rate[O.loc[o, "currency"], m, "期中平均"] / M for o, m, v in zip(P.org_id, P.month, P.amount_local)]
v = S["step"]; chk = lambda k, site, hq, bu: ok("company landing: " + k, [v[k]["site"], v[k]["hq"], v[k]["bu"]] == [round(x / M) for x in (site, -hq, -bu)] and v[k]["alone"] == v[k]["site"] + v[k]["hq"] + v[k]["bu"] and v[k]["total"] == v[k]["alone"] + v[k]["sub"], (v[k], site / M, hq / M, bu / M))
chk("予算", pf("予算", a8 + f4), B[isg("間接")(B.org_id)].amount_jpy.sum(), B[isg("直接")(B.org_id)].amount_jpy.sum()); chk("前回", s8 + pf("前回", f4), cost("間接", "前回", False), cost("直接", "前回", False)); chk("間接部門の入力", s8 + pf("前回", f4), cost("間接", "今回", False), cost("直接", "今回", False))
chk("12月の締め", s8 + sd + pf("前回", q4), cost("間接", "今回", True), cost("直接", "今回", True)); chk("拠点の入力", s8 + sd + pf("今回", q4), cost("間接", "今回", True), cost("直接", "今回", True))
SP_ = D["sub_plan"]; SP_["mil"] = SP_.profit_local * SP_.unit * SP_.rate_jpy / M; sa8 = (P[P.month.isin(a8)].jpy * P[P.month.isin(a8)].sign).sum()
ok("subsidiary plan: profit formula and rates", (SP_.sales_local - SP_.direct_cost_local - SP_.common_cost_local == SP_.profit_local).all() and all(abs(rate[c, m, t] - r) < 1e-12 for c, m, t, r in zip(SP_.currency, SP_.month, SP_.rate_type, SP_.rate_jpy)) and (SP_[["sales_local", "direct_cost_local", "common_cost_local"]] > 0).all().all())
for k, x in (("予算", SP_[SP_.version == "予算"].mil.sum()), ("前回", sa8 + SP_[SP_.version == "前回"].mil.sum()), ("12月の締め", sa8 + SP_[SP_.version == "今回"].mil.sum())): ok("company landing, subsidiaries: " + k, abs(x - v[k]["sub"]) < .2, (x, v[k]["sub"]))
ok("subsidiaries unchanged by the other steps", v["間接部門の入力"]["sub"] == v["前回"]["sub"] and all(v[k]["sub"] == v["12月の締め"]["sub"] for k in ("拠点の入力", "案1", "案2")))
e_ = D["sub_estimate"]; sp12 = SP_[(SP_.version == "今回") & (SP_.month == dec)].set_index("org_id"); ok("December in the plan equals the estimate by account, and the session 2 screen", all(e_[(e_.org_id == o) & (e_.account_id < "S1")].amount_local.sum() == sp12.loc[o, "sales_local"] for o in sp12.index) and [x[2] for x in S["sub_input"]] == sp12.sales_local.tolist())
nb = D["next_year_budget"].set_index("org_id"); ok("next year's budget: 12 departments, reviews come down, merger figures match", len(nb) == 12 and (nb.first_review_jpy >= nb.second_review_jpy).all() and (nb.second_review_jpy >= nb.final_review_jpy).all() and [nb.final_review_jpy[c] / M for c in ("HQ05", "HQ06")] == S["merge"]["budget28"] and [round(nb.current_forecast_jpy[c] / M, 1) for c in ("HQ05", "HQ06")] == S["merge"]["forecast"] and nb.current_forecast_jpy.sum() == cost("間接", "今回", True), nb)
fee = round(S["hires_moved"] * S["hire_fee"]) * M
for k, f in (("案1", 0), ("案2", fee)): chk(k, s8 + sd + pf("今回", q4) - pf("今回", q4, K) + pf(k, q4), cost("間接", "今回", True) - f, cost("直接", "今回", True))
c1, c2 = D["input_card_hq"], D["input_card_site"]; ok("session 2 card adds up to the change in the forecast of the support departments", c1.change.sum() == cost("間接", "今回", False) - cost("間接", "前回", False) == 41 * M)
ok("hires on the site card equal the hires behind the recruiting cost", (c2.experienced_hires_new - c2.experienced_hires_previous).sum() == 8 and round(c1[c1.account_name == "採用費"].change.sum() / M / S["hire_fee"], 6) == 8)
acc = D["dim_account"].set_index("account_name").account_id; mgmt = B.set_index(["org_id", "account_id", "month"]).amount_jpy; lim = [n / mgmt[o, acc[a], m] for o, a, m, n in zip(c1.org_id, c1.account_name, c1.month, c1.new_forecast)]
ok("correct inputs stay under the limit (8x), thousand-yen slips exceed it", max(lim) < 8 and min(lim) * 1000 > 8, lim)
E = D["sub_estimate"]; ej = pd.Series([a * unit[O.loc[o, "currency"]] * r / M for o, a, r in zip(E.org_id, E.amount_local, E.rate_used)], index=pd.MultiIndex.from_arrays([E.org_id, E.account_id])); rj = P[P.month == dec].groupby(["org_id", "account_id"]).jpy.sum()
sg = D["dim_sub_account"].set_index("account_id").sign; df = {(o, a): round(round(ej[o, a], 1) - round(rj[o, a], 1), 1) for o, a in ej.index}
for o in E.org_id.unique(): df[o, "OP"] = round(round(sum(sg[a] * ej[o, a] for a in ej[o].index), 1) - round(sum(sg[a] * rj[o, a] for a in rj[o].index), 1), 1)
show = {k: x for k, x in df.items() if abs(x) >= 1}; ok("reconciliation shows exactly the seeded differences", sorted(show.values()) == sorted(x[4] for x in S["recon"]) and len(show) == 8 and len(df) == S["recon_items"], (show, S["recon"]))
why = D["diff_reason"]; ok("every difference has a recorded reason", {k[0] for k in show} == set(why.org_id))
q = P[(P.org_id == "SB01") & (P.month == dec)]; op = round((q.jpy * q.sign).sum(), 1)
for i, w in enumerate(("before", "after")): t = S["seg"][i]; ok("Malaysia PL %s: segments add up to the operating profit" % w, round(sum(x["sales"] - x["direct"] - x["common"] for x in t), 1) == op and abs(sum(x["rate"] for x in t) - 1) < 1e-9, (t, op))
old = D["org_change"]; old = old[old.new_org_id == "HQ21"].old_org_id.tolist(); ppl = D["org_person"]; ppl = ppl[ppl.org_id.isin(old) & ppl.role.isin(["入力", "承認"])]; rep = D["org_report"]; rep = rep[rep.org_id.isin(old)].report_id.unique()
ok("merger impact: people and reports", len(ppl) == S["merge"]["people_in_out"] == 4 and len(rep) == len(S["merge"]["reports"]) == 6)
new_ids = set(D["org_change"].new_org_id) - set(O.index); dep = {"dim_person": 0, "org_person": 0, "org_report": 0, "diff_reason": 0, "sub_pl": 0, "fact_site_plan": 0, "fact_cost_lines": 0}
ok("every org_id exists", all(set(D[t].org_id) <= set(O.index) for t in dep) and new_ids == {"HQ21", "HQ22", "BU21"}); ok("every person and report exists", set(D["org_person"].person_id) <= set(D["dim_person"].person_id) and set(why.person_id) <= set(D["dim_person"].person_id) and set(D["org_report"].report_id) <= set(D["dim_report"].report_id))
ok("column names are plain English", all(re.fullmatch(r"[a-z][a-z0-9_]*", c) for t in D.values() for c in t.columns)); m = D["new_company_account_map"]; ok("three accounts of the new company are left to map", m.account_id_at_start.isna().sum() == 3 and m.account_id_answer.notna().all())
ok("no missing values", all(not t.drop(columns=[c for c in ("vendor", "account_id_at_start") if c in t]).isna().any().any() for t in D.values()))
b = S["mgmt_list"]; ok("list for the planning team adds up", [round(sum(x[i] for x in b), 1) for i in (2, 3)] == [S["mgmt_after"][2], S["mgmt_after"][0]] and round(sum(x[4] for x in b) - 20, 1) == S["mgmt_after"][1], S["mgmt_after"])
for c, t in S["hq_screen"].items(): ok("screen " + c, all(abs(sum(r[1:6]) - r[6]) < .05 and abs(r[6] - r[7] - r[8]) < .05 for r in t) and abs(sum(r[6] for r in t) - next(x[4] for x in b if x[0] == c) + (20 if c == "HQ10" else 0)) < .05, t)
ns, cb, b28 = D["next_year_site"], D["input_card_budget"].set_index("org_id"), S["budget28"]; now3 = sp[(sp.version == "今回")]; half = lambda x: (x + .5) // 1
land = {s: (st[(st.org_id == s) & st.month.isin(a8 + [dec])].site_profit.sum() + now3[now3.org_id == s].site_profit.sum()) / M for s in cb.index}
ok("next year's site budget: this year's landing equals the company sheet", all(ns[(ns.version == "今年度の着地") & (ns.org_id == s)].site_profit_mil.iloc[0] == land[s] for s in land) and sum(land.values()) == v["拠点の入力"]["site"] == b28["landing"])
y = ns[ns.fiscal_year == "FY28"]; ok("next year's site budget: people x utilisation x price x 12", (half(y.headcount * y.utilization * y.price_mil * 12) == y.own_revenue_mil).all() and (half(y.headcount * y.labor_per_head_mil * 12) == y.labor_cost_mil).all() and (half(y.own_revenue_mil * .016) == y.project_expense_mil).all())
ok("next year's site budget: profit formula", ((ns.own_revenue_mil + ns.partner_profit_mil - ns.labor_cost_mil - ns.project_expense_mil + ns.mgmt_adjustment_mil - ns.site_profit_mil).abs() < 1e-6).all())
t28 = ns.groupby("version").site_profit_mil.sum(); ok("next year's site budget: totals of the reviews and the target", [t28["1st"], t28["2nd"]] == [b28["first"], b28["second"]] and abs(t28["Final"] - b28["target"]) < .3 and b28["final"] == b28["target"] == ns[ns.version == "1st"].target_profit_mil.sum() and t28["1st"] < t28["2nd"] < b28["target"], t28)
ok("next year's site budget: the card gives the second review, the locked site keeps its plan", all(cb.loc[x.org_id, "headcount_new"] == x.headcount and cb.loc[x.org_id, "utilization_new"] == x.utilization and cb.loc[x.org_id, "profit_new_mil"] == x.site_profit_mil for x in ns[ns.version == "2nd"].itertuples()) and ns[(ns.version == "Final") & (ns.org_name == b28["locked"])].mgmt_adjustment_mil.iloc[0] == 0)
kp, sk = D["kpi_adjust"].set_index("org_id"), D["sub_kpi"].set_index("org_id"); ok("KPI adjustment: FTE by working hours, two companies change", all(kp.loc[o, "adjusted_value_answer"] == sk.loc[o, "employees"] - sk.loc[o, "of_which_part_time"] / 2 and kp.loc[o, "reported_value"] == sk.loc[o, "fte_reported"] for o in kp.index) and [o for o in kp.index if kp.loc[o, "adjusted_value_answer"] != kp.loc[o, "reported_value"]] == ["SB01", "SB03"])
print(n_ok, "checks passed")
