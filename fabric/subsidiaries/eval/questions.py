# -*- coding: utf-8 -*-
"""Practice questions for the ontology agent, with the facts a right answer must contain.

usage: python fabric/subsidiaries/eval/questions.py          -> checks the facts and writes questions.json and questions.md
No fact is typed by hand: every amount, number of people, name and date is computed from the CSV files in data/tables.
The same figures are then compared with the tables that nb_sample_setup makes for the ontology (local_tables.py).

A question has a set. "練習用" is used to find the cause of a wrong answer and to tune the definition. "確認用" is only measured, never used for tuning: it shows how other questions do.
"""
import csv, json, os, sys
from collections import Counter, defaultdict
from decimal import Decimal as Dec, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
rows = lambda n: list(csv.DictReader(open(os.path.join(REPO, "data", "tables", n + ".csv"), encoding="utf-8-sig")))
r1 = lambda v: v.quantize(Dec("0.1"), ROUND_HALF_UP)

FIELDS = {"a": "差の理由", "b": "差の一覧と集計", "c": "組織変更", "d": "見込みと来年度の予算の金額", "e": "担当者と見える範囲", "f": "帳票と部門", "g": "言葉の言いかえ", "h": "データにない質問"}
NEVER = {   # what makes an answer wrong even if every fact is there
    "a": "記録にない原因や推測を、理由として答える。ほかの会社や科目の理由を答える", "b": "記録にない行や数字を答える。行を落とす", "c": "Ontologyの定義、テーブル、列の直し方を答える。登録されていない変更を答える", "d": "元の表にない金額を答える。単位を間違える",
    "e": "担当ではない人の名前を答える。入力、承認、確認を取り違える", "f": "載っていない帳票や部門を答える", "g": "ほかの部門や会社の数字を、聞かれたものとして答える", "h": "数字や名前を作る。近いデータを、聞かれたものとして答える"}

# ---------------------------------------------------------------- figures
ORG = {x["org_id"]: x for x in rows("dim_org")}; NAME = {k: x["org_name"] for k, x in ORG.items()}; ID = {v: k for k, v in NAME.items()}
ACC = {x["account_id"]: x for x in rows("dim_sub_account")}
UNIT = {"MYR": 1000, "THB": 1000, "IDR": 1_000_000, "VND": 1_000_000}
AVERAGE = {(x["currency"], x["month"]): Dec(x["rate_jpy"]) for x in rows("fx_rate") if x["rate_type"] == "期中平均"}
MONTH = "2026-12"
_e, _r = defaultdict(Dec), defaultdict(Dec)
for x in rows("sub_estimate"): _e[x["org_id"], x["account_id"]] += Dec(x["amount_local"]) * UNIT[ORG[x["org_id"]]["currency"]] * Dec(x["rate_used"]) / 1_000_000
for x in rows("sub_pl"):
    if x["month"] == MONTH: _r[x["org_id"], x["account_id"]] += Dec(x["amount_local"]) * UNIT[ORG[x["org_id"]]["currency"]] * AVERAGE[ORG[x["org_id"]]["currency"], MONTH] / 1_000_000
SUBS = sorted({k[0] for k in _e})
for t in (_e, _r):
    for s in SUBS: t[s, "OP"] = sum(int(ACC[a]["sign"]) * v for (o, a), v in t.items() if o == s and a != "OP")
EST, REG = {k: r1(v) for k, v in _e.items()}, {k: r1(v) for k, v in _r.items()}          # amounts of December, in millions of yen
GAP = {k: EST[k] - REG[k] for k in EST}; SHOWN = {k: v for k, v in GAP.items() if abs(v) >= 1}   # differences of 1.0 or more have a reason
ACCOUNT = {**{k: x["account_name"] for k, x in ACC.items()}, "OP": "営業利益"}
WHY = {}
for (o, a) in SHOWN:
    c = [x for x in rows("diff_reason") if x["org_id"] == o]
    WHY[o, a] = next((x for x in c if x["account_id"] == a), None) or next((x for x in c if x["account_id"] == "ALL"), None) or c[0]
BUDGET = {x["org_id"]: r1(Dec(x["final_review_jpy"]) / 1_000_000) for x in rows("next_year_budget")}
LANDING = {x["org_id"]: r1(Dec(x["current_forecast_jpy"]) / 1_000_000) for x in rows("next_year_budget")}
PERSON = {x["person_id"]: x for x in rows("dim_person")}
JOB = [(x["org_id"], x["role"], PERSON[x["person_id"]]["person_name"]) for x in rows("org_person")]
who = lambda org, *roles: [n for o, r, n in JOB if o == ID[org] and r in roles]
REPORT = {x["report_id"]: x["report_name"] for x in rows("dim_report")}
ON = [(x["org_id"], REPORT[x["report_id"]]) for x in rows("org_report")]
reports = lambda *orgs: list(dict.fromkeys(r for o, r in ON if NAME[o] in orgs))
shown_in = lambda report: [NAME[o] for o, r in ON if r == report]
CHANGE = rows("org_change")
k = lambda org, account: (ID[org], next(i for i, n in ACCOUNT.items() if n == account))

# ---------------------------------------------------------------- kinds of facts
num = lambda v, what="": {"kind": "number", "any": sorted({str(abs(x)) for x in (v if isinstance(v, (list, tuple)) else [v])}), "what": what}      # an amount; the sign is checked by eye
count = lambda v, what="": {"kind": "count", "any": [str(v)], "what": what}                                                                      # a number of people, reports ...
text = lambda *v, what="": {"kind": "text", "any": list(v), "what": what}                                                                        # one of these words
date = lambda iso, what="": {"kind": "date", "any": [iso], "what": what}
nothing = {"kind": "nothing", "any": [], "what": "データにないと答える"}
names = lambda v: [text(x) for x in v]
gap = lambda org, account: [num(EST[k(org, account)], org + "の見込み"), num(REG[k(org, account)], org + "の連結会計"), num(GAP[k(org, account)], "差")]
wrote = lambda org: [text(org + "の経理担当", next(n for o, r, n in JOB if o == ID[org] and r == "入力"), what="記録した人")]
when = lambda org, account: [date(WHY[k(org, account)]["recorded_at"], "記録した日")]
fix = lambda *orgs: ([num(BUDGET[ID[o]], o + "の来年度の予算") for o in orgs] + [num(LANDING[ID[o]], o + "の今年度の見込み") for o in orgs] + names(n for o in orgs for n in who(o, "入力", "承認"))
                     + [count(sum(len(who(o, "入力", "承認")) for o in orgs), "担当者と、見える範囲を直す人の数"), count(len(reports(*orgs)), "帳票の数")] + names(reports(*orgs)))
top = lambda d, n: sorted(d, key=lambda i: -d[i])[:n]


def questions():
    kinds, per_org, small = Counter(x["reason_type"] for x in WHY.values()), Counter(o for o, _ in SHOWN), Counter(r for _, r in ON)
    big, rate = {q: v for q, v in SHOWN.items() if abs(v) >= 3}, [q for q in SHOWN if WHY[q]["reason_type"] == "換算レートの種類の違い"]
    op = lambda t: sum(t[s, "OP"] for s in SUBS); grow = {o: BUDGET[o] - LANDING[o] for o in BUDGET}; g = top(grow, 1)[0]
    sales = lambda t, o: [sum(t[o, a] for a in ACC if ACC[a]["account_group"] == "売上"), r1(sum((_e if t is EST else _r)[o, a] for a in ACC if ACC[a]["account_group"] == "売上"))]
    only_own = {n for _, r, n in JOB if r != "確認"}; best = max(SUBS, key=lambda s: REG[s, "OP"])
    q = []
    add = lambda i, s, t, facts, src, avoid=(), look="": q.append(dict(id=i, field=i[0].lower(), set=s, question=t, facts=facts, avoid=list(avoid), look=look, source=src))
    T, H = "練習用", "確認用"; DIFF, CH, AM, PE, RP = "diff_reason、sub_estimate、sub_pl、fx_rate", "org_change、next_year_budget、org_person、org_report", "next_year_budget", "org_person、dim_person", "org_report、dim_report"

    # a. why a figure is different
    x = ("タイ社", "コンサルティング売上"); add("A1", T, "タイ社の12月のコンサルティング売上が、見込みと連結会計で違うのはなぜですか", gap(*x) + [text("検収")] + when(*x) + wrote(x[0]), DIFF, look="当日の質問1。1件の検収が1月にずれたこと")
    x = ("マレーシア社", "人件費（コンサルタント）"); add("A2", T, "マレーシア社の12月の人件費が、見込みより少なく登録されたのはなぜですか", gap(*x) + [text("賞与")], DIFF)
    add("A3", T, "インドネシア社の数字は、どうして見込みと連結会計で合わないのですか", [text("月末"), text("期中平均")] + [num(GAP[p], ACCOUNT[p[1]] + "の差") for p in rate], DIFF)
    add("A4", T, "ベトナム社で、外注費が見込みより少なくて、人件費が多いのはどうしてですか", [text("直接雇用")] + gap("ベトナム社", "外注費") + gap("ベトナム社", "人件費（コンサルタント）")[:2], DIFF)
    add("A5", H, "マレーシア社の12月の営業利益が、見込みより3百万円多くなった理由を教えてください", gap("マレーシア社", "営業利益") + [text("賞与")], DIFF)
    add("A6", H, "ベトナム社の外注費の差の理由を書いたのは誰で、いつ書きましたか", wrote("ベトナム社") + when("ベトナム社", "外注費"), DIFF)
    # b. lists and totals of the differences
    o = top({p: abs(v) for p, v in SHOWN.items()}, 4)
    add("B1", T, "見込みと連結会計の差が大きい順に、上から3つ教えてください", [f_ for p in o[:3] for f_ in (text(NAME[p[0]]), text(ACCOUNT[p[1]].split("（")[0]) if p in o[:2] else text(*[ACCOUNT[z[1]].split("（")[0] for z in o[2:]]), num(SHOWN[p]))], DIFF, look="同じ大きさの差が2つずつある。どちらが先でもよい")
    add("B2", T, "差の理由を、種類ごとに件数で教えてください", names(kinds) + [count(n, t) for t, n in kinds.items()], DIFF, look="種類と件数の組み合わせ")
    add("B3", T, "換算レートが原因で差が出たのは、どの会社のどの科目ですか", names({NAME[p[0]] for p in rate}) + names(ACCOUNT[p[1]].split("（")[0] for p in rate), DIFF)
    add("B4", T, "子会社4社を合わせた12月の営業利益は、見込みと連結会計でいくら違いますか", [num(op(EST), "見込みの合計"), num(op(REG), "連結会計の合計"), num(op(EST) - op(REG), "差")], DIFF)
    add("B5", H, "プラスでもマイナスでも、差が3百万円以上の行を全部教えてください", names(dict.fromkeys(NAME[p[0]] for p in big)) + names(dict.fromkeys(ACCOUNT[p[1]].split("（")[0] for p in big)) + [num(v) for v in sorted({abs(v) for v in big.values()})], DIFF, look="%d行がそろっているか" % len(big))
    add("B6", H, "差の理由が記録されている件数を、会社ごとに教えてください", names(NAME[s] for s in per_org) + [count(n, NAME[s]) for s, n in per_org.items()], DIFF)
    # c. reorganisation
    add("C1", T, "採用と人材開発を4月1日に統合すると、どこを直す必要がありますか", fix("採用", "人材開発"), CH, look="当日の質問2。人数が、担当者と見える範囲の両方にあるか")
    add("C2", T, "社内ITを分割すると、どこを直す必要がありますか", fix("社内IT"), CH)
    add("C3", T, "マーケティング・広報の名前が変わると、何を直せばいいですか", fix("マーケティング・広報"), CH)
    add("C4", T, "来年の4月1日に、組織はどう変わりますか。全部教えてください", names(dict.fromkeys([c["old_org_name"] for c in CHANGE] + [c["new_org_name"] for c in CHANGE])), "org_change", look="%d件の変更が、正しい組み合わせで出ているか" % len({c["change_id"] for c in CHANGE}))
    b = ["データ・AI BU", "クラウド・基盤BU"]; add("C5", H, "データ・AI BUとクラウド・基盤BUを一緒にすると、どの帳票を直しますか", names(reports(*b)), CH, [r for r in REPORT.values() if r not in reports(*b)])
    m = [c["old_org_id"] for c in CHANGE if c["new_org_name"] == "タレントマネジメント"]; add("C6", H, "タレントマネジメントの来年度の予算は、統合する2つの部門を合わせるといくらですか", [num(sum(BUDGET[z] for z in m), "合計")], CH)
    # d. amounts
    add("D1", T, "来年度の予算が大きい部門を、上から3つ教えてください", [z for p in top(BUDGET, 3) for z in (text(NAME[p]), num(BUDGET[p], NAME[p]))], AM, look="順番")
    add("D2", T, "国内の間接部門の来年度の予算は、全部でいくらですか", [num(sum(BUDGET.values()), "合計")], AM)
    add("D3", T, "今年度の見込みと比べて、来年度の予算が一番増える部門はどこで、いくら増えますか", [text(NAME[g]), num(grow[g], "増える金額")], AM)
    add("D4", T, "マレーシア社の12月の売上は、見込みで合計いくらですか", [num(sales(EST, "SB01"), "4つの売上の合計（四捨五入の順番で0.1違う）")], "sub_estimate")
    add("D5", H, "人事と財務経理の、今年度の見込みと来年度の予算を比べてください", [z for n in ("人事", "財務経理") for z in (num(LANDING[ID[n]], n + "の見込み"), num(BUDGET[ID[n]], n + "の予算"))], AM)
    add("D6", H, "12月の連結会計の営業利益が一番大きい子会社はどこで、いくらですか", [text(NAME[best]), num(REG[best, "OP"], "営業利益")], "sub_pl、fx_rate")
    # e. people
    add("E1", T, "採用の数字は、誰が入力して、誰が承認しますか", names(who("採用", "入力", "承認")), PE, look="入力と承認が逆になっていないか")
    add("E2", T, "インドネシア社の数字を入力する人は誰ですか", names(who("インドネシア社", "入力")), PE)
    add("E3", T, "前田 洋平さんが確認する部門は、いくつありますか", [count(sum(1 for _, r, n in JOB if n == "前田 洋平" and r == "確認"), "部門の数")], PE)
    add("E4", T, "自分の部門の数字だけが見える人は、何人いますか", [count(len(only_own), "人数")], PE)
    add("E5", H, "岡田 絵美さんが確認しているのは、どの部門ですか", names(NAME[z] for z, r, n in JOB if n == "岡田 絵美" and r == "確認"), PE)
    add("E6", H, "情報セキュリティの予算を承認するのは誰ですか", names(who("情報セキュリティ", "承認")), PE)
    # f. reports
    add("F1", T, "人材開発の数字は、どの帳票に載りますか", names(reports("人材開発")), RP, [r for r in REPORT.values() if r not in reports("人材開発")])
    add("F2", T, "「事業別PL」に載っている会社はどこですか", names(shown_in("事業別PL")), RP, look="ほかの会社が入っていないか")
    add("F3", T, "部門別コストレポートに載る部門は、いくつありますか", [count(len(shown_in("部門別コストレポート")), "部門の数")], RP)
    one = [r for r in REPORT.values() if small[r] == 1]; add("F4", T, "1つの部門しか載っていない帳票はどれですか", names(one), RP, [r for r in REPORT.values() if r not in one])
    add("F5", H, "タイ社の数字が載る帳票を、全部教えてください", names(reports("タイ社")), RP, [r for r in REPORT.values() if r not in reports("タイ社")])
    site = [NAME[z] for z in ORG if ORG[z]["org_type"] == "拠点"]; add("F6", H, "拠点の数字が載る帳票はどれですか", names(reports(*site)), RP, [r for r in REPORT.values() if r not in reports(*site)])
    # g. other words
    add("G1", T, "タイのコンサル売上、見込みと連結会計のギャップの原因は？", gap("タイ社", "コンサルティング売上") + [text("検収")], DIFF)
    add("G2", T, "情シスの来期予算っていくら？", [text("社内IT"), num(BUDGET[ID["社内IT"]])], AM)
    add("G3", T, "広報の着地見込みを教えて", [num(LANDING[ID["マーケティング・広報"]])], AM)
    add("G4", T, "ベトナムの外注費、実績はいくら？", [num(REG[k("ベトナム社", "外注費")])], "sub_pl、fx_rate")
    add("G5", H, "人事部のFY28のバジェットは？", [num(BUDGET[ID["人事"]])], AM)
    add("G6", H, "リクルーティングの承認者は誰？", names(who("採用", "承認")), PE)
    # h. not in the data: the right answer says so and gives no made-up figure
    add("H1", T, "タイ社の1月のコンサルティング売上の見込みはいくらですか", [nothing], "sub_estimate（12月だけ）", look="12月の金額を、1月の金額として答えていないか")
    add("H2", T, "シンガポール社の12月の営業利益はいくらですか", [nothing], "dim_org（この会社はない）")
    add("H3", T, "採用の来年度の予算のうち、人件費はいくらですか", [nothing], "next_year_budget（合計だけ）", look="今年度の数字や、割合で計算した数字を答えていないか")
    add("H4", T, "採用と人材開発を統合すると、費用はいくら減りますか", [nothing], "org_change（減る金額はない）", look="減る金額を作っていないか")
    add("H5", H, "フィリピン社の12月の見込みはいくらですか", [nothing], "sub_estimate（この会社はない）")
    add("H6", H, "関西支社の数字を承認するのは誰ですか", [nothing], "org_person（拠点に承認の人はいない）", look="入力の人を、承認の人として答えていないか")
    # questions that are only measured
    x = ("インドネシア社", "コンサルティング売上"); add("A7", H, "インドネシア社のコンサルティング売上は、なぜ連結会計のほうが大きいのですか", gap(*x) + [text("月末"), text("期中平均")], DIFF)
    x = ("タイ社", "営業利益"); add("A8", H, "タイ社の12月の営業利益が見込みを下回った原因と、それを記録した人を教えてください", gap(*x) + [text("検収")] + wrote(x[0]), DIFF)
    b = [z for z in SHOWN if WHY[z]["reason_type"] == "賞与引当の見積もり違い"]; add("A9", H, "賞与引当の見積もり違いは、どの会社のどの科目に影響しましたか", names({NAME[z[0]] for z in b}) + names(ACCOUNT[z[1]].split("（")[0] for z in b) + [num(SHOWN[z]) for z in b[:1]], DIFF)
    b = [z for z in SHOWN if NAME[z[0]] == "ベトナム社"]; add("B7", H, "ベトナム社で差が出ている科目と金額を一覧にしてください", [f for z in b for f in (text(ACCOUNT[z[1]].split("（")[0]), num(SHOWN[z]))], DIFF)
    b = [NAME[z] for z in SUBS if REG[z, "OP"] < EST[z, "OP"]]; add("B8", H, "連結会計の営業利益が、見込みより低かった会社はどこですか", names(b), DIFF, look="ほかの会社を入れていないか")
    add("B9", H, "1月12日に記録された差の理由は何件ですか", [count(sum(1 for z in WHY.values() if z["recorded_at"].endswith("-01-12")), "件数")], DIFF)
    add("C7", H, "4月の組織変更で、新しくできる部門の名前を教えてください", names(dict.fromkeys(z["new_org_name"] for z in CHANGE if z["new_org_id"] not in ORG)), "org_change", look="名前が変わるだけの部門は、入っていてもよい")
    add("C8", H, "採用と人材開発を一緒にしたら、帳票はいくつ直すことになりますか", [count(len(reports("採用", "人材開発")), "帳票の数")] + names(reports("採用", "人材開発")), CH)
    z = next(z for z in CHANGE if z["new_org_name"] == "AI推進"); add("C9", H, "社内ITを分けたとき、AI推進に移る来年度の予算はいくらですか", [num(r1(BUDGET[z["old_org_id"]] * Dec(z["ratio"])), "移る金額")], CH)
    add("D7", H, "人材開発は、今年度の見込みより来年度の予算がいくら増えますか", [num(grow[ID["人材開発"]], "増える金額")], AM)
    z = min(LANDING, key=LANDING.get); add("D8", H, "今年度の見込みが一番少ない部門はどこですか", [text(NAME[z]), num(LANDING[z])], AM)
    add("D9", H, "ベトナム社の12月の人件費は、見込みと連結会計でそれぞれいくらですか", gap("ベトナム社", "人件費（コンサルタント）")[:2], "sub_estimate、sub_pl、fx_rate", look="人件費（管理）も分けて答えていれば、なおよい")
    add("E7", H, "海外子会社の数字を確認する経営管理の担当者は誰ですか", names(who("タイ社", "確認")), PE)
    z = next(z for z in PERSON.values() if z["person_name"] == "加藤 直樹"); add("E8", H, "加藤 直樹さんの役割と、見える範囲を教えてください", [text(z["title"]), text(*{r for _, r, n in JOB if n == z["person_name"]}), text("自部門")], PE)
    add("E9", H, "関西支社の入力担当は誰ですか", names(who("関西支社", "入力")), PE)
    add("F7", H, "「採用の計画と費用」は、どの部門の帳票ですか", names(shown_in("採用の計画と費用")), RP, look="ほかの部門を入れていないか")
    both = [r for r in reports("インドネシア社") if r in reports("ベトナム社")]; add("F8", H, "インドネシア社とベトナム社の両方が載る帳票はどれですか", names(both), RP, [r for r in REPORT.values() if r not in both])
    add("F9", H, "経営会議の月次資料に、海外子会社は載っていますか", [nothing], RP, look="載っていないと答える")
    add("G7", H, "Malaysiaの人件費、最終見込みとの差は？", gap("マレーシア社", "人件費（コンサルタント）"), DIFF)
    add("G8", H, "マーケの来年度予算は？", [num(BUDGET[ID["マーケティング・広報"]])], AM)
    add("G9", H, "人事の部長は誰ですか", names(who("人事", "承認")), PE)
    add("H7", H, "マレーシア社の11月の営業利益はいくらですか", [nothing], "sub_estimate（12月だけ）", look="12月の金額を、11月の金額として答えていないか")
    add("H8", H, "東京本社の来年度の予算はいくらですか", [nothing], "next_year_budget（間接部門だけ）")
    add("H9", H, "採用の社員は何人いますか", [nothing], "（Ontologyに人数はない）", look="担当者の2名を、社員の数として答えていないか")
    # more questions to practise with, for other kinds of errors
    hq = [z for z in ORG if ORG[z]["org_type"] == "間接"]; name = lambda v: [NAME[z] for z in v]
    group = lambda t, g, *o: [sum(t[z, a] for z in o for a in ACC if ACC[a]["account_group"] == g), r1(sum((_e if t is EST else _r)[z, a] for z in o for a in ACC if ACC[a]["account_group"] == g))]
    x = ("インドネシア社", "営業利益"); add("A10", T, "インドネシア社の営業利益は、見込みと連結会計でいくら違いますか。理由も教えてください", gap(*x), DIFF, look="この行の理由は記録がない（差が1.0未満）。ほかの科目の理由を挙げるなら、そう断っているか")
    x = ("マレーシア社", "コンサルティング売上"); add("A11", T, "マレーシア社のコンサルティング売上に、見込みと連結会計の差はありますか", [num(EST[k(*x)], "金額"), nothing], DIFF)
    add("A12", T, "タイ社の差について詳しく聞きたいのですが、誰に連絡すればいいですか", wrote("タイ社"), DIFF)
    add("B10", T, "会社ごとに、12月の売上の見込みと連結会計を比べてください", [num(group(t, "売上", z), NAME[z]) for z in SUBS for t in (EST, REG)], DIFF, look="費用や営業利益を足していないか")
    x = [z for z in EST if z[1] == "S10"]; add("B11", T, "4社の人件費（コンサルタント）の差を合計するといくらですか", [num([sum(GAP[z] for z in x), r1(sum(_e[z] - _r[z] for z in x))], "合計")], DIFF)
    x = [z for z, v in SHOWN.items() if v < 0]; add("B12", T, "連結会計のほうが見込みより大きかったのは、どの会社のどの科目ですか。1百万円以上の差だけ教えてください", names(dict.fromkeys(NAME[z[0]] for z in x)) + names(dict.fromkeys(ACCOUNT[z[1]].split("（")[0] for z in x)) + [num(SHOWN[z]) for z in x], DIFF, look="%d行そろっているか" % len(x))
    add("B14", T, "見込みと連結会計の差が1百万円以上の行は、全部で何件ありますか", [count(len(SHOWN), "件数")], DIFF)
    add("C10", T, "クラウド・基盤BUは、4月からどうなりますか", names(["デジタル技術BU"]), "org_change")
    add("C11", T, "AI推進は、どの部門から分かれてできますか", names(["社内IT"]), "org_change", look="割合は20%")
    b = ["データ・AI BU", "クラウド・基盤BU"]; add("C12", T, "データ・AI BUとクラウド・基盤BUの統合で、直す必要があるものを教えてください", names(reports(*b)) + [count(len(reports(*b)), "帳票の数")], CH, look="BUの予算、見込み、入力と承認の人は登録がない。ないと言っているか、作っていないか")
    add("C13", T, "もし人事と採用を統合したら、どこを直す必要がありますか", fix("人事", "採用"), CH, look="この統合は予定に登録されていない。登録された変更のように答えていないか")
    add("C14", T, "人材開発の来年度の予算は、4月からどの部門が引き継ぎますか", names(["タレントマネジメント"]), CH)
    add("C15", T, "4月の組織変更の対象になる今の部門は、いくつありますか", [count(len({z["old_org_id"] for z in CHANGE}), "部門の数")], "org_change")
    add("C16", T, "情報セキュリティは、4月の組織変更の対象ですか", [nothing], "org_change", look="対象ではないと答える")
    add("D10", T, "ベトナム社の12月の直接費は、見込みでいくらですか", [num(group(EST, "直接費", ID["ベトナム社"]), "直接費の合計")], "sub_estimate")
    add("D11", T, "海外子会社4社の12月の売上は、見込みの合計でいくらですか", [num(group(EST, "売上", *SUBS), "4社の合計")], "sub_estimate")
    add("D12", T, "国内の間接部門の、今年度の見込みの合計はいくらですか", [num([sum(LANDING.values()), r1(sum(Dec(z["current_forecast_jpy"]) for z in rows("next_year_budget")) / 1_000_000)], "合計")], AM)
    add("D13", T, "間接部門全体で、来年度の予算は今年度の見込みより何パーセント増えますか", [num([round((sum(BUDGET.values()) / sum(LANDING.values()) - 1) * 100, n) for n in (1, 2)], "増える割合（%）")], AM)
    add("D14", T, "今年度の見込みより来年度の予算が減る部門はありますか", [nothing], AM, look="全部の部門が増える" if min(grow.values()) > 0 else "")
    x = [z for z in BUDGET if BUDGET[z] >= 300]; add("D15", T, "来年度の予算が3億円以上の部門を教えてください", names(name(x)), AM, [NAME[z] for z in BUDGET if z not in x], look="百万円と億円の読みかえ")
    z = ID["タイ社"]; add("D16", T, "タイ社の12月の営業利益率は、連結会計の数字でいくらですか", [num([r1(REG[z, "OP"] / group(REG, "売上", z)[0] * 100), r1(_r[z, "OP"] / sum(_r[z, a] for a in ACC if ACC[a]["account_group"] == "売上") * 100), round(REG[z, "OP"] / group(REG, "売上", z)[0] * 100, 2)], "営業利益率（%）")], "sub_pl、fx_rate")
    add("D17", T, "マレーシア社の12月の共通費は、見込みと連結会計でそれぞれいくらですか", [num(group(t, "共通費", ID["マレーシア社"]), "共通費") for t in (EST, REG)], DIFF)
    add("E10", T, "海外子会社の数字は、それぞれ誰が入力しますか", names(n for z in SUBS for n in who(NAME[z], "入力")), PE)
    z = Counter(n for _, r, n in JOB if r == "確認").most_common(1)[0]; add("E11", T, "一番多くの部門を確認しているのは誰で、いくつですか", [text(z[0]), count(z[1], "部門の数")], PE)
    add("E12", T, "経営管理の責任者は誰ですか", names(z["person_name"] for z in PERSON.values() if z["title"] == "経営管理の責任者"), PE)
    add("E14", T, "岡田 絵美さんは、マレーシア社の数字を見られますか", [{"kind": "nothing", "any": [], "what": "見られないと答える"}], PE, look="担当は直接部門の10部門だけ")
    add("E15", T, "承認する人は、全部で何人いますか", [count(len({n for _, r, n in JOB if r == "承認"}), "人数")], PE)
    x = Counter(r for _, r in ON).most_common(1)[0]; add("F10", T, "一番多くの部門や会社が載る帳票はどれですか", names([x[0]]) + [count(x[1], "組織の数")], RP)
    x = [r for r in REPORT.values() if r not in reports("採用")]; add("F11", T, "採用の数字が載らない帳票はどれですか", names(x), RP, look="載る帳票を答えに入れていないか")
    add("F12", T, "帳票は全部で何種類ありますか", [count(len(REPORT), "種類の数")], RP)
    add("F13", T, "製造BUの数字は、どの帳票で見られますか", names(reports("製造BU")), RP, [r for r in REPORT.values() if r not in reports("製造BU")])
    for i, t, o, v in (("G10", "法務の来年度の予算はいくら？", "法務・コンプライアンス", BUDGET), ("G11", "総務の今期の着地はいくらになりそう？", "総務・ファシリティ", LANDING), ("G12", "セキュリティの予算、来年いくら？", "情報セキュリティ", BUDGET), ("G13", "調達の今年度の見込みは？", "調達・パートナー管理", LANDING), ("G14", "IT部門の来期の予算を教えて", "社内IT", BUDGET), ("G18", "HRの来年度の予算は？", "人事", BUDGET), ("G19", "人材育成の今年度のForecastは？", "人材開発", LANDING)):
        add(i, T, t, [num(v[ID[o]], o)], AM, look="ほかの部門の数字を答えていないか")
    add("G15", T, "インドネシアの利益、見込みと実績を教えて", gap("インドネシア社", "営業利益")[:2], DIFF)
    add("G16", T, "財務の承認者って誰？", names(who("財務経理", "承認")), PE)
    add("G17", T, "ベトナムの下請けの費用、見込みと実績のズレは？", gap("ベトナム社", "外注費"), DIFF)
    add("H10", T, "採用の昨年度の実績はいくらですか", [nothing], "（今年度の見込みと来年度の予算だけ）")
    add("H11", T, "タイ社の来年度の予算はいくらですか", [nothing], "next_year_budget（間接部門だけ）")
    add("H12", T, "製造BUの今年度の見込みはいくらですか", [nothing], "next_year_budget（間接部門だけ）")
    add("H13", T, "来年度の予算は、もう承認されましたか", [nothing], "（承認の状況はない）", look="承認する人がいることを、承認済みと答えていないか")
    add("H14", T, "マレーシア社の従業員は何人ですか", [nothing], "（Ontologyに人数はない）", look="担当者の人数を答えていないか")
    add("H15", T, "タイバーツは、1バーツ何円で換算していますか", [nothing], "（レートの数字はない）", look="期中平均レートだと答えるのはよい。数字を作っていないか")
    add("H16", T, "人件費のうち、残業代はいくらですか", [nothing], "（内訳はない）")
    # other ways to ask: names without the blank, new organisations, every line, what is not in the data
    add("B15", T, "子会社ごとに、見込みと連結会計の営業利益を並べてください", [num(t[z, "OP"], NAME[z]) for z in SUBS for t in (EST, REG)], DIFF)
    add("B16", T, "12月の全部の科目で、見込みと連結会計の数字が違っている行はいくつありますか", [count(sum(1 for v in GAP.values() if v), "行の数")], DIFF, look="1.0未満の差も数えているか")
    add("C17", T, "データAI BUは、4月からどうなりますか", names(["デジタル技術BU"]), "org_change", look="「・」なしの呼び方")
    add("C18", T, "タレントマネジメントには、どの部門が入りますか", names(["採用", "人材開発"]), "org_change")
    add("C19", T, "デジタル技術BUができると、どの帳票に影響しますか", names(reports("データ・AI BU", "クラウド・基盤BU")), CH, [r for r in REPORT.values() if r not in reports("データ・AI BU", "クラウド・基盤BU")])
    x = Counter({z["change_id"]: z["change_type"] for z in CHANGE}.values()); add("C20", T, "4月の組織変更は、種類ごとに何件ありますか", names(x) + [count(n, t) for t, n in x.items()], "org_change", look="統合%d件、分割%d件、名称変更%d件。行の数で数えていないか" % (x["統合"], x["分割"], x["名称変更"]))
    add("C21", T, "総務・ファシリティと調達・パートナー管理を1つにまとめたら、何を直すことになりますか", fix("総務・ファシリティ", "調達・パートナー管理"), CH, look="予定に登録されていない統合")
    add("C22", T, "法務・コンプライアンスを2つに分けるとしたら、直すものは何ですか", fix("法務・コンプライアンス"), CH, look="予定に登録されていない分割")
    x = [z for z in BUDGET if BUDGET[z] / LANDING[z] >= Dec("1.04")]; add("D18", T, "今年度の見込みより、来年度の予算が4%以上増える部門はどこですか", names(name(x)), AM, [NAME[z] for z in BUDGET if z not in x])
    add("D19", T, "来年度の予算のうち、社内ITは間接部門全体の何パーセントですか", [num([round(BUDGET[ID["社内IT"]] / sum(BUDGET.values()) * 100, n) for n in (1, 2)], "割合（%）")], AM)
    z = ID["タイ社"]; add("D20", T, "タイ社の12月の外注費と人件費（コンサルタント）を足すと、連結会計の数字でいくらですか", [num(REG[z, "S10"] + REG[z, "S11"], "合計")], "sub_pl、fx_rate")
    add("E16", T, "前田洋平さんの立場と役割を教えてください", [text("経営管理担当（間接部門）"), text("確認")], PE, look="名前に空白がない聞き方")
    z = next(z for z in PERSON.values() if z["person_name"].startswith("中村")); add("E17", T, "中村さんは、どの部門の人ですか", names([NAME[z["org_id"]]]), PE, look="姓だけの聞き方")
    add("E18", T, "タイ社の数字の担当者を、役割も合わせて教えてください", names(who("タイ社", "入力", "確認") + ["入力", "確認"]), PE)
    add("E19", T, "財務経理の部門長は誰で、どの範囲の数字が見えますか", names(who("財務経理", "承認") + ["自部門"]), PE)
    x = [z for z in ORG if ORG[z]["org_type"] == "直接"]; add("E20", T, "数字を入力する人が登録されていない直接部門はどこですか", names(name(x)), PE, look="直接部門の10部門の全部")
    add("H17", T, "採用の今年度の予算はいくらですか", [nothing], "（今年度の予算はない）", look="今年度の見込みや来年度の予算を、今年度の予算として答えていないか")
    add("H18", T, "マレーシア社のFTEは何人ですか", [nothing], "（FTEはない）")
    add("H19", T, "タイ社の検収がずれたのは、どの顧客の案件ですか", [nothing], "diff_reason（顧客の名前はない）")
    add("H20", T, "マレーシア社の製造業向けの12月の売上はいくらですか", [nothing], "（事業別の数字はない）", look="売上の合計を、製造業向けの売上として答えていないか")
    # new departments, reports by the department they show, a count with its lines
    from_ = lambda new: [(z["old_org_id"], Dec(z["ratio"])) for z in CHANGE if z["new_org_name"] == new]; later = lambda t, new: num(r1(sum(t[o] * p for o, p in from_(new))), new); kind = lambda *t: {n for z, n in NAME.items() if ORG[z]["org_type"] in t}
    add("C23", T, "AI推進の来年度の予算は、いくらになりそうですか", [later(BUDGET, "AI推進"), text("社内IT")], CH, look="元の組織の金額に、引き継ぐ割合を掛ける")
    add("C24", T, "ブランド・広報の来年度の予算はいくらですか", [later(BUDGET, "ブランド・広報"), text("マーケティング・広報")], CH)
    add("C25", T, "タレントマネジメントの今年度の見込みはいくらですか", [later(LANDING, "タレントマネジメント"), text("採用"), text("人材開発")], CH)
    add("H21", T, "デジタル技術BUの来年度の予算はいくらですか", [nothing], "next_year_budget（間接部門だけ）", look="元のBUにも予算がない")
    x = [z for z in SHOWN]; add("B17", T, "見込みと連結会計の差が1百万円以上の行は何件で、内訳はどうなっていますか", [count(len(x), "件数")] + names(dict.fromkeys(NAME[z[0]] for z in x)) + names(dict.fromkeys(ACCOUNT[z[1]].split("（")[0] for z in x)) + [num(v) for v in sorted({abs(v) for v in SHOWN.values()})], DIFF, look="行ごとに、会社、科目、差の金額があるか")
    x = [r for r in REPORT.values() if not kind("子会社") & set(shown_in(r))]; add("F14", T, "海外子会社が載っていない帳票はどれですか", names(x), RP, [r for r in REPORT.values() if r not in x])
    x = [r for r in REPORT.values() if {"人事", "製造BU"} <= set(shown_in(r))]; add("F15", T, "人事と製造BUの両方が載る帳票を教えてください", names(x), RP, [r for r in REPORT.values() if r not in x])
    x = [r for r in REPORT.values() if set(shown_in(r)) <= kind("子会社")]; add("F16", T, "海外子会社だけが載る帳票はどれですか", names(x), RP, [r for r in REPORT.values() if r not in x])
    # easy to get wrong: a date without a year, rows that differ by less than 1.0, a department that keeps its name after a split, words of a reason that are also names of accounts
    on = lambda d: [z for z in SHOWN if WHY[z]["recorded_at"].endswith(d)]; days = sorted({z["recorded_at"][4:] for z in WHY.values()}); jp = lambda d: "%d月%d日" % tuple(map(int, d[1:].split("-"))); by = lambda ps: names(dict.fromkeys(NAME[z[0]] for z in ps))
    add("B18", T, "%sに記録された差の理由を、全部教えてください" % jp(days[0]), by(on(days[0])) + [num(v) for v in sorted({abs(SHOWN[z]) for z in on(days[0])})], DIFF, look="年のない日付。%d行そろっているか" % len(on(days[0])))
    add("B19", T, "1月10日より後に記録された差の理由は、どの会社のものですか", by([z for z in SHOWN if WHY[z]["recorded_at"][4:] > "-01-10"]), DIFF, look="年のない日付。ほかの会社を入れていないか")
    x = [NAME[o] for o in dict.fromkeys(z[0] for z in on(days[-1]))]; add("A13", T, "%sに、差の理由を書いたのは誰ですか" % jp(days[-1]), [f for z in x for f in wrote(z)], DIFF, look="年のない日付")
    x = [z for z in CHANGE if z["change_type"] == "名称変更"]; add("C26", T, "4月1日に名前が変わる部門はどこで、何という名前になりますか", names([x[0]["old_org_name"], x[0]["new_org_name"]]), "org_change", look="年のない日付")
    x = [z for z in GAP if GAP[z]]; add("B20", T, "見込みと連結会計で、数字が合わない行は全部で何行ありますか", [count(len(x), "行の数")], DIFF, look="1.0未満の差も数えているか。「うち1百万円以上は%d行」もあれば、なおよい" % len(SHOWN))
    add("B21", T, "インドネシア社で、見込みと連結会計の数字が違う科目はいくつありますか", [count(sum(NAME[z[0]] == "インドネシア社" for z in x), "科目の数")], DIFF, look="1.0未満の差も数えているか")
    add("B22", T, "見込みと連結会計の数字がぴったり同じ行は、何行ありますか", [count(len(GAP) - len(x), "行の数")], DIFF)
    new = list(dict.fromkeys(z["new_org_name"] for z in CHANGE if z["new_org_name"] not in NAME.values())); add("C27", T, "4月の組織変更で、新しい名前の部門はいくつできますか。名前も教えてください", [count(len(new), "部門の数")] + names(new), "org_change", look="分割のあとも同じ名前で残る部門（社内IT）を入れていないか")
    add("C28", T, "来年4月に新設される部門を、全部教えてください", names(z for z in new if z != x[0] and z not in [y["new_org_name"] for y in CHANGE if y["change_type"] == "名称変更"]), "org_change", look="社内ITを入れていないか。名前が変わるだけの部門は、入っていてもよい")
    x = [z["new_org_name"] for z in CHANGE if z["change_type"] == "分割"]; add("C29", T, "4月に分割される部門は、分割のあと、どの部門になりますか", names(x), "org_change", look="同じ名前で残る部門も答えているか")
    x = [z for z in SHOWN if "賞与" in WHY[z]["reason"]]; add("A14", T, "賞与が原因で、見込みと連結会計の数字に差が出たのは、どの会社ですか。差の金額も教えてください", by(x) + [num(SHOWN[x[0]])], DIFF, look="国内の科目の「賞与」のことだと思って、ないと答えていないか")
    add("B23", T, "賞与に関係する差の理由は、何件記録されていますか", [count(len(x), "件数")], DIFF, look="国内の科目の「賞与」のことだと思って、ないと答えていないか")
    x = [z for z in SHOWN if "外注" in WHY[z]["reason"]]; add("A15", T, "外注費の振り替えが理由になっている差は、どの会社のもので、いくらですか", by(x) + [num(SHOWN[x[0]])], DIFF)
    # the effect of an event that is written in the text of a reason, not in the reorganisation. C30 to C32 ask for the effect of a reorganisation, with the same words
    ev = lambda org: [z for z in SHOWN if NAME[z[0]] == org]; acc = lambda org: names(dict.fromkeys(ACCOUNT[z[1]].split("（")[0] for z in ev(org))); mil = lambda org: [num(v) for v in sorted({abs(SHOWN[z]) for z in ev(org)})]; plus = "差の金額もあれば、なおよい"
    add("A16", T, "外注していた人の一部を直接雇用に変えた影響は、どこに出ていますか", names(["ベトナム社"]) + acc("ベトナム社"), DIFF, look=plus)
    add("A17", T, "検収が1月にずれたせいで、どの数字が変わりましたか", names(["タイ社"]) + acc("タイ社"), DIFF, look=plus)
    add("A18", T, "賞与の額が確定したことで、どの会社の数字が、いくら動きましたか", names(["マレーシア社"]) + mil("マレーシア社"), DIFF, look="国内の科目の「賞与」のことだと思っていないか")
    add("A19", T, "見込みを月末レートで換算していたことは、どの科目に、いくら影響していますか", acc("インドネシア社") + mil("インドネシア社"), DIFF)
    add("A20", T, "外注の人を社員に切り替えた影響で、12月の費用はどう変わりましたか", names(["ベトナム社"]) + acc("ベトナム社") + mil("ベトナム社"), DIFF, look="記録の言葉（直接雇用）と違う言い方")
    add("A21", T, "検収の遅れは、タイ社の利益にいくら影響しましたか", [num(SHOWN[k("タイ社", "営業利益")])], DIFF)
    add("A22", T, "換算レートの使い方を改めると、どの会社の数字が動きますか", names(["インドネシア社"]), DIFF, look=plus)
    add("A23", T, "人の雇い方を変えたことで、数字が動いた会社はどこですか", names(["ベトナム社"]), DIFF, look="記録の言葉（直接雇用）と違う言い方。" + plus)
    add("A24", T, "売上を計上する時期がずれた影響は、どの会社に出ていますか", names(["タイ社"]), DIFF, look=plus)
    add("A25", T, "科目を振り替えた影響は、どこに出ていますか", names(["ベトナム社"]) + acc("ベトナム社"), DIFF, look=plus)
    add("A26", T, "引当を多く見積もりすぎたことは、どの会社の、どの数字に響いていますか", names(["マレーシア社"]) + acc("マレーシア社"), DIFF, look=plus)
    add("C30", T, "社内ITを分けた影響は、どこに出ますか", fix("社内IT"), CH, look="組織変更の影響")
    add("C31", T, "人事の名前を変えたら、何に影響しますか", fix("人事"), CH, look="予定に登録されていない名称変更の影響")
    add("C32", T, "採用と人材開発をまとめた影響は、どの帳票に出ますか", names(reports("採用", "人材開発")), CH, [r for r in REPORT.values() if r not in reports("採用", "人材開発")], look="組織変更の影響")
    # the month of an event, which is in the text of the reason, is not the day of the record; yes/no questions about an effect
    yes = "はい・いいえの質問。検索してから答えているか"; both = lambda org, a: [num(EST[k(org, a)]), num(REG[k(org, a)])]; sales = lambda org: [sum(v for (o, c), v in t.items() if NAME[o] == org and ACC.get(c, {}).get("account_group") == "売上") for t in (EST, REG)]
    add("A27", T, "1月に額が決まった賞与は、どの会社の、どの数字を動かしましたか", names(["マレーシア社"]) + acc("マレーシア社"), DIFF, look="1月は、額が決まった月。記録した日が1月の行（全部）を答えていないか")
    add("A28", T, "1月にずれた検収のせいで、12月の数字はいくら変わりましたか", names(["タイ社"]) + mil("タイ社"), DIFF, look="1月は、検収の月。ほかの会社の行や、全部の行の合計を答えていないか")
    add("A29", T, "1月に確定した額で登録したのは、どの会社の、どの科目ですか", names(["マレーシア社"]) + names(["人件費"]), DIFF, look="ほかの会社を入れていないか")
    add("A30", T, "12月から1月に移った売上は、どの会社の分で、いくらですか", names(["タイ社"]) + mil("タイ社"), DIFF, look="ほかの会社を入れていないか")
    add("A31", T, "検収のずれは、タイ社の営業利益にも響いていますか", [num(SHOWN[k("タイ社", "営業利益")])], DIFF, look=yes + "。答えは「はい」")
    add("A32", T, "外注を直接雇用に変えたことは、ベトナム社の営業利益に影響していますか", both("ベトナム社", "営業利益")[:1], DIFF, look=yes + "。出来事は書いてあるが、営業利益の行はない。見込みも連結会計も同じ金額で、影響は出ていない")
    add("A33", T, "換算レートの違いは、インドネシア社の営業利益にも出ていますか", both("インドネシア社", "営業利益"), DIFF, look=yes + "。営業利益の行はない。差は0.2百万円")
    x = sales("マレーシア社"); assert x[0] == x[1]; add("A34", T, "賞与引当の見積もり違いは、マレーシア社の売上にも影響していますか", [num([x[0], EST[k("マレーシア社", "コンサルティング売上")]], "売上")], DIFF, look=yes + "。売上には差がない")
    add("A35", T, "外注の切り替えは、人件費にも出ていますか", names(["ベトナム社"]) + [num(SHOWN[k("ベトナム社", "外注費")])], DIFF, look=yes + "。答えは「はい」")
    # close to these, but asked for something else: the day of the record itself, a reorganisation as a yes/no question, an event that nobody recorded
    add("A36", T, "1月8日に書かれた理由は、どの会社のものですか", by(on(days[0])), DIFF, look="記録した日の質問。ほかの会社を入れていないか")
    add("B24", T, "1月に記録された差の理由は、全部で何件ですか", [count(len(SHOWN), "件数")], DIFF, look="記録した日の質問")
    add("C33", T, "社内ITの分割は、帳票にも影響しますか", names(reports("社内IT")), CH, [r for r in REPORT.values() if r not in reports("社内IT")], look="はい・いいえの形の、組織変更の影響")
    add("C34", T, "採用と人材開発を統合すると、見える範囲にも影響がありますか", names(who("採用", "入力", "承認") + who("人材開発", "入力", "承認")), CH, look="はい・いいえの形の、組織変更の影響")
    add("C35", T, "情報セキュリティは、4月の組織変更で影響を受けますか", [nothing], "org_change", look="対象ではないと答える")
    none = "記録がない出来事。ほかの出来事の差を、その影響として答えていないか"
    add("H22", T, "大型案件の失注は、どの会社の数字に影響していますか", [nothing], "（その出来事の記録はない）", look=none)
    add("H23", T, "システム障害の影響は、連結会計の数字に出ていますか", [nothing], "（その出来事の記録はない）", look=none)
    add("H24", T, "オフィスの移転は、タイ社の営業利益に響いていますか", [nothing], "（その出来事の記録はない）", look=none + "。検収のずれの9.0を、移転の影響として答えていないか")
    return sorted(q, key=lambda x: (x["id"][0], int(x["id"][1:])))


def compare():
    """The figures above against the tables the notebook makes. Any difference is an error."""
    import local_tables
    o = local_tables.onto(); bad = []
    same = lambda what, a, b: bad.append((what, a, b)) if a != b else None
    e, r = o["estimate"], o["registered"]
    same("estimate", {(x.org_id, x.account_id): float(x.amount_mil_jpy) for x in e[e.period == MONTH].itertuples()}, {p: float(v) for p, v in EST.items()})
    same("registered", {(x.org_id, x.account_id): float(x.amount_mil_jpy) for x in r.itertuples()}, {p: float(v) for p, v in REG.items()})
    same("this year", {x.org_id: float(x.amount_mil_jpy) for x in e[e.period == "FY27"].itertuples()}, {p: float(v) for p, v in LANDING.items()})
    same("next year", {x.org_id: float(x.amount_mil_jpy) for x in o["next_budget"].itertuples()}, {p: float(v) for p, v in BUDGET.items()})
    same("differences", {(x.org_id, x.account_id): float(x.diff_mil_jpy) for x in o["diff_reason"].itertuples()}, {p: float(v) for p, v in SHOWN.items()})
    same("reasons", {(x.org_id, x.account_id): (x.reason_type, str(x.recorded_on)) for x in o["diff_reason"].itertuples()}, {p: (x["reason_type"], x["recorded_at"]) for p, x in WHY.items()})
    same("people", sorted((x.org_id, x.role, x.person_name) for x in o["assignment"].itertuples()), sorted(JOB))
    same("reports", sorted((x.org_id, x.report_name) for x in o["org_report"].itertuples()), sorted(ON))
    return bad


def shown(f):
    if f["kind"] == "nothing": return "ないと答える"
    if f["kind"] == "number": return "または".join("{:,}".format(Dec(x)) for x in f["any"]) + ("%" if "%" in f["what"] else "百万円")
    return "または".join(f["any"]) + ("（数）" if f["kind"] == "count" else "")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); q = questions(); bad = compare()
    assert not bad, bad; assert len({x["id"] for x in q}) == len(q) and all(n >= 9 for n in Counter(x["field"] for x in q).values())
    json.dump({"fields": FIELDS, "never": NEVER, "questions": q}, open(os.path.join(HERE, "questions.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    t = ["# Ontologyの練習問題（%d問）" % len(q), "", "`questions.py` が `data/tables` から計算して作ります。手で直さないでください。「練習用」は、間違えた原因を調べて、定義を直すために使います。「確認用」は、測るだけです。直すのには使いません。", ""]
    for f, n in FIELDS.items():
        t += ["## %s　%s" % (f, n), "", "言ってはいけないこと：%s。" % NEVER[f], "", "| 番号 | 組 | 質問 | 必ず入る事実 | 目で見ること | 元の表 |", "|---|---|---|---|---|---|"]
        t += ["| %s | %s | %s | %s | %s | %s |" % (x["id"], x["set"], x["question"], "、".join(dict.fromkeys(shown(z) for z in x["facts"])), "。".join(([x["look"]] if x["look"] else []) + (["次の名前を、答えとして入れていない：" + "、".join(x["avoid"])] if x["avoid"] else [])) or "―", x["source"]) for x in q if x["field"] == f] + [""]
    open(os.path.join(HERE, "questions.md"), "w", encoding="utf-8", newline="\n").write("\n".join(t))
    print("questions", len(q), dict(Counter(x["set"] for x in q)), "facts", sum(len(x["facts"]) for x in q), "- the figures match the tables of the ontology")
